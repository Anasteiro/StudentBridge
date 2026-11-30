import test from "node:test";
import assert from "node:assert/strict";
import { keepAlive } from "../keepalive.js";

// Newer Node versions have their own navigator (with Web Locks), so each test sets the browser APIs it wants
// and puts the original back afterwards.
const original = Object.getOwnPropertyDescriptor(globalThis, "navigator");
const restore = () => { if (original) Object.defineProperty(globalThis, "navigator", original); else delete globalThis.navigator; };

test("without any browser APIs it still returns and stops cleanly", () => {
  Object.defineProperty(globalThis, "navigator", { value: {}, configurable: true });
  try {
    const k = keepAlive();
    assert.equal(k.state.audio, false);
    assert.equal(k.state.lock, false);
    k.stop();
    assert.equal(k.state.stopped, true);
  } finally { restore(); }
});

test("takes a Web Lock and releases it on stop", async () => {
  let released = false;
  Object.defineProperty(globalThis, "navigator", { value: { locks: { request: (_n, cb) => { const p = cb(); p.then(() => (released = true)); return p; } } }, configurable: true });
  const k = keepAlive();
  assert.equal(k.state.lock, true);
  k.stop();
  await new Promise((r) => setTimeout(r, 5));
  assert.equal(released, true);
  restore();
});
