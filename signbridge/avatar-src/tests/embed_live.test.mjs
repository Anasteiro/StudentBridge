import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WEB = path.resolve(HERE, "../../web");
const SIGNPLAYER_SRC = fs.readFileSync(path.join(WEB, "signplayer.js"), "utf8");
const EMBED_SRC = fs.readFileSync(path.join(WEB, "embed.js"), "utf8");

function makeHarness({ allowed = "http://127.0.0.1:8100,http://localhost:8100", micError = null } = {}) {
  const sent = [];
  const listeners = {};
  const pushedTokens = [];
  const sockets = [];
  const audioTracks = [];
  let audioCtxClosed = false;
  let getUserMediaCalls = 0;

  const badge = {
    hidden: true,
    classes: new Set(),
    classList: {
      toggle(cls, on) { if (on) badge.classes.add(cls); else badge.classes.delete(cls); },
    },
  };
  const liveText = { textContent: "" };
  const stage = { classList: { add() {}, remove() {} }, replaceChildren() {} };
  const nowEl = { textContent: "" };
  const honestyEl = { hidden: false, textContent: "Αυτόματη νοηματική · πρωτότυπο · δεν αντικαθιστά διερμηνέα" };

  class FakeWebSocket {
    constructor(url) {
      this.url = url;
      this.readyState = 1;
      this.closed = false;
      this.sentFrames = [];
      sockets.push(this);
    }
    send(buf) { this.sentFrames.push(buf); }
    close() {
      this.readyState = 3;
      this.closed = true;
      if (this.onclose) this.onclose();
    }
    receive(obj) {
      if (this.onmessage) this.onmessage({ data: JSON.stringify(obj) });
    }
  }

  class FakeMediaStream {
    constructor(tracks) { this._tracks = tracks; }
    getTracks() { return this._tracks; }
    getAudioTracks() { return this._tracks; }
  }

  class FakeAudioContext {
    constructor(opts) { this.sampleRate = opts?.sampleRate; }
    createMediaStreamSource() { return { connect() {} }; }
    createScriptProcessor() { return { connect() {}, disconnect() {}, onaudioprocess: null }; }
    close() { audioCtxClosed = true; }
  }

  class FakeSignPlayer {
    constructor() {
      this.queue = [];
      this.running = false;
    }
    push(toks) { pushedTokens.push(toks); }
    clear() { this.queue = []; }
    enableAvatar() { return Promise.resolve(); }
    disableAvatar() {}
  }

  const parentObj = {
    postMessage(msg, targetOrigin) { sent.push({ msg: JSON.parse(JSON.stringify(msg)), targetOrigin }); },
  };
  const win = {
    parent: parentObj,
    location: { origin: "http://127.0.0.1:8000" },
    addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
  };

  const sandbox = {
    window: win,
    location: win.location,
    URL,
    Int16Array,
    Math,
    Promise,
    setTimeout,
    clearTimeout,
    setInterval: () => 0,
    document: {
      referrer: "http://127.0.0.1:8100/workspace/1",
      querySelector: (sel) => (sel.includes("sb-embed-origins") ? { content: allowed } : null),
      getElementById: (id) => ({ stage, now: nowEl, liveBadge: badge, liveText, honesty: honestyEl }[id] || null),
      createElement: () => ({ className: "", textContent: "", append() {} }),
    },
    navigator: {
      mediaDevices: {
        getUserMedia() {
          getUserMediaCalls++;
          if (micError) return Promise.reject(micError);
          const track = { kind: "audio", stopped: false, stop() { this.stopped = true; } };
          audioTracks.push(track);
          return Promise.resolve(new FakeMediaStream([track]));
        },
      },
    },
    WebSocket: FakeWebSocket,
    MediaStream: FakeMediaStream,
    AudioContext: FakeAudioContext,
    fetch: () => Promise.resolve({ ok: true, json: () => Promise.resolve([]) }),
  };

  const ctx = vm.createContext(sandbox);
  // Load real LiveStream from signplayer.js, while letting FakeSignPlayer spy on player.push()
  vm.runInContext(SIGNPLAYER_SRC.replace("class SignPlayer", "var SignPlayer = class SignPlayer"), ctx);
  ctx.SignPlayer = FakeSignPlayer;
  vm.runInContext(EMBED_SRC, ctx);

  function sendFromParent(data, origin = "http://127.0.0.1:8100", source = parentObj) {
    for (const fn of listeners.message || []) fn({ origin, source, data });
  }

  return {
    sent,
    sockets,
    audioTracks,
    pushedTokens,
    badge,
    honestyEl,
    sendFromParent,
    getUserMediaCalls: () => getUserMediaCalls,
    isAudioCtxClosed: () => audioCtxClosed,
  };
}

const flush = () => new Promise((r) => setTimeout(r, 10));

test("embed refuses sb.live messages from foreign origins", async () => {
  const h = makeHarness();
  await flush();
  h.sent.length = 0;

  h.sendFromParent({ type: "sb.live", on: true }, "https://evil.example");
  await flush();
  assert.equal(h.getUserMediaCalls(), 0);
  assert.equal(h.sockets.length, 0);
  assert.equal(h.sent.length, 0);
  assert.equal(h.badge.hidden, true);
});

test("embed sb.live streams /ws/live states, captions, signs finals, and stops all mic tracks", async () => {
  const h = makeHarness();
  await flush();
  h.sent.length = 0;

  h.sendFromParent({ type: "sb.live", on: true }, "http://127.0.0.1:8100");
  await flush();

  assert.equal(h.getUserMediaCalls(), 1);
  assert.equal(h.sockets.length, 1);
  assert.equal(h.sockets[0].url, "ws://127.0.0.1:8000/ws/live");
  assert.deepEqual(h.sent[0], { msg: { type: "sb.live.state", state: "starting" }, targetOrigin: "http://127.0.0.1:8100" });

  // Server ready -> listening + mic badge shown
  h.sockets[0].receive({ type: "status", text: "ready", saving: false });
  assert.equal(h.badge.hidden, false);
  assert.deepEqual(h.sent.at(-1), { msg: { type: "sb.live.state", state: "listening" }, targetOrigin: "http://127.0.0.1:8100" });

  // Server busy
  h.sockets[0].receive({ type: "status", text: "busy" });
  assert.deepEqual(h.sent.at(-1), { msg: { type: "sb.live.state", state: "busy" }, targetOrigin: "http://127.0.0.1:8100" });

  // Partial caption -> final:false (not pushed to signer yet)
  h.sockets[0].receive({ type: "partial", text: "σήμερα μιλάμε", stable: "σήμερα" });
  assert.deepEqual(h.sent.at(-1), { msg: { type: "sb.caption", text: "σήμερα μιλάμε", final: false }, targetOrigin: "http://127.0.0.1:8100" });
  assert.equal(h.pushedTokens.length, 0);

  // Final segment -> final:true + pushed to signer
  const toks = [{ type: "sign", word: "σήμερα", gloss: "ΣΗΜΕΡΑ", pose: "/poses/today.json", ms: 1000 }];
  h.sockets[0].receive({ type: "final", segment: { text: "σήμερα μιλάμε", tokens: toks } });
  assert.deepEqual(h.sent.at(-1), { msg: { type: "sb.caption", text: "σήμερα μιλάμε", final: true }, targetOrigin: "http://127.0.0.1:8100" });
  assert.equal(h.pushedTokens.length, 1);
  assert.equal(h.pushedTokens[0][0].gloss, "ΣΗΜΕΡΑ");

  // Stop live -> closes WS, stops ALL mic tracks, closes AudioContext, hides badge, emits off
  h.sendFromParent({ type: "sb.live", on: false }, "http://127.0.0.1:8100");
  assert.equal(h.sockets[0].closed, true);
  assert.equal(h.audioTracks.length, 1);
  assert.equal(h.audioTracks[0].stopped, true);
  assert.equal(h.isAudioCtxClosed(), true);
  assert.equal(h.badge.hidden, true);
  assert.equal(h.honestyEl.hidden, false);
  assert.deepEqual(h.sent.at(-1), { msg: { type: "sb.live.state", state: "off" }, targetOrigin: "http://127.0.0.1:8100" });

  // Every outgoing postMessage targeted the exact allowed origin (never "*")
  assert.ok(h.sent.every((s) => s.targetOrigin === "http://127.0.0.1:8100"));
});

test("embed sb.live emits error state when microphone permission is denied", async () => {
  const err = Object.assign(new Error("denied"), { name: "NotAllowedError" });
  const h = makeHarness({ micError: err });
  await flush();
  h.sent.length = 0;

  h.sendFromParent({ type: "sb.live", on: true }, "http://127.0.0.1:8100");
  await flush();
  assert.equal(h.badge.hidden, true);
  const last = h.sent.at(-1);
  assert.equal(last.targetOrigin, "http://127.0.0.1:8100");
  assert.equal(last.msg.type, "sb.live.state");
  assert.equal(last.msg.state, "error");
  assert.ok(last.msg.message.includes("μικρόφωνο"));
});
