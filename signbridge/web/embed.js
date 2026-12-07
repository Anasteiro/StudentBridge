// SignBridge embed: only the signer, driven by the parent page through postMessage (docs/SPEC.md §3).
// Accepts messages only from the origins the server wrote into <meta name="sb-embed-origins"> and answers only to
// the origin that sent the message. Text and live mic audio stay on this computer (same origin) and nowhere else.
(function () {
  "use strict";
  var meta = document.querySelector('meta[name="sb-embed-origins"]');
  var ALLOWED = (meta ? meta.content : "").split(",").map(function (s) { return s.trim(); }).filter(Boolean);
  // ?honesty=host: the host page shows the "automatic, prototype, not an interpreter" label itself (SPEC §3), so the
  // footer would only repeat it. Without the parameter (any other host) the footer always stays.
  if (/[?&]honesty=host(&|$)/.test(location.search)) {
    var hon = document.getElementById("honesty");
    if (hon) hon.hidden = true;
  }
  var player = new SignPlayer(document.getElementById("stage"), document.getElementById("now"), "");
  var liveBadge = document.getElementById("liveBadge");
  var liveText = document.getElementById("liveText");
  var settings = { speed: 1, captions: true };
  var parentOrigin = null;
  var pending = [];        // [{id, coverage, notes}] waiting for the player to finish
  var chain = Promise.resolve();
  var liveStream = null;   // active LiveStream instance (from signplayer.js)
  var micStream = null;    // active MediaStream from getUserMedia
  var liveStarting = false;
  var liveGen = 0;

  function send(msg) {
    if (parentOrigin && window.parent !== window) window.parent.postMessage(msg, parentOrigin);
  }

  function setLiveBadge(state) {
    if (!liveBadge) return;
    var active = state === "starting" || state === "listening" || state === "busy";
    liveBadge.hidden = !active;
    liveBadge.classList.toggle("is-busy", state === "busy" || state === "starting");
    if (liveText) {
      if (state === "starting") liveText.textContent = "Ζωντανά · σύνδεση…";
      else if (state === "busy") liveText.textContent = "Ζωντανά · αναμονή…";
      else liveText.textContent = "Ζωντανά · μικρόφωνο ενεργό";
    }
  }

  function emitLiveState(state, message) {
    setLiveBadge(state);
    var msg = { type: "sb.live.state", state: state };
    if (message) msg.message = String(message);
    send(msg);
  }

  function releaseMedia() {
    if (liveStream) {
      try { liveStream.stop(); } catch (e) {}
      liveStream = null;
    }
    if (micStream) {
      try {
        var tracks = micStream.getTracks ? micStream.getTracks() : [];
        for (var i = 0; i < tracks.length; i++) tracks[i].stop();
      } catch (e) {}
      micStream = null;
    }
    liveStarting = false;
  }

  function stopLive(silent) {
    liveGen++;
    releaseMedia();
    if (!silent) emitLiveState("off");
    else setLiveBadge("off");
  }

  function scaleTokens(tokens, speedOverride) {
    var s = speedOverride || settings.speed || 1;
    var out = (tokens || []).map(function (t) { return Object.assign({}, t, { rate: (t.rate || 1) * s }); });
    if (!settings.captions) out = out.filter(function (t) { return t.type !== "caption"; });
    return out;
  }

  function startLive(vocab) {
    if (liveStream || liveStarting) return;
    if (!navigator.mediaDevices || typeof navigator.mediaDevices.getUserMedia !== "function") {
      emitLiveState("error", "Ο περιηγητής δεν υποστηρίζει μικρόφωνο σε αυτό το πλαίσιο.");
      return;
    }
    var myGen = ++liveGen;
    liveStarting = true;
    emitLiveState("starting");
    navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } })
      .then(function (stream) {
        if (myGen !== liveGen) {
          var tracks = stream && stream.getTracks ? stream.getTracks() : [];
          for (var i = 0; i < tracks.length; i++) tracks[i].stop();
          return;
        }
        micStream = stream;
        liveStarting = false;
        var origin = (window.location && window.location.origin) ? window.location.origin : "http://127.0.0.1:8000";
        liveStream = new LiveStream(stream, origin, {
          vocab: typeof vocab === "string" ? vocab : "",
          final: function (seg) {
            if (myGen !== liveGen || !seg) return;
            if (seg.text) send({ type: "sb.caption", text: String(seg.text), final: true });
            var tokens = scaleTokens(seg.tokens || []);
            if (tokens.length) player.push(tokens);
          },
          partial: function (text) {
            if (myGen !== liveGen || !text) return;
            send({ type: "sb.caption", text: String(text), final: false });
          },
          status: function (text) {
            if (myGen !== liveGen) return;
            if (text === "ready") emitLiveState("listening");
            else if (text === "busy") emitLiveState("busy");
          },
          error: function (errMsg) {
            if (myGen !== liveGen) return;
            releaseMedia();
            emitLiveState("error", errMsg || "Σφάλμα ζωντανής σύνδεσης.");
          },
        });
        liveStream.start();
      })
      .catch(function (e) {
        if (myGen !== liveGen) return;
        releaseMedia();
        var msg = (e && e.name === "NotAllowedError")
          ? "Δεν δόθηκε άδεια για το μικρόφωνο."
          : ((e && e.message) || "Δεν ήταν δυνατή η πρόσβαση στο μικρόφωνο.");
        emitLiveState("error", msg);
      });
  }

  // kind of each word for the parent's "what was signed" view (SPEC §3)
  function notesOf(tokens) {
    return tokens.map(function (t) {
      var kind = t.type === "sign" ? (t.quarantined ? "unreviewed" : "sign")
        : t.type === "spell" ? "spelled" : "missing";
      return { word: t.heard || t.word || "", kind: kind };
    }).filter(function (n) { return n.word; });
  }

  function sign(id, text, speed) {
    var s = speed || settings.speed || 1;
    // Sentences stay in order, but one slow or failed request must never hold up every sentence after it (seen:
    // words arrived late or never while SignBridge restarted): 6 s limit per try, one retry, then reported.
    function match(attempt) {
      var ctl = typeof AbortController !== "undefined" ? new AbortController() : null;
      var timer = ctl ? setTimeout(function () { ctl.abort(); }, 6000) : null;
      return fetch("/api/match", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: String(text || "").slice(0, 4000) }),
        signal: ctl ? ctl.signal : undefined,
      }).then(function (r) {
        if (timer) clearTimeout(timer);
        if (!r.ok) throw new Error("Ο διακομιστής απάντησε " + r.status);
        return r.json();
      }, function (e) {
        if (timer) clearTimeout(timer);
        throw e;
      }).catch(function (e) {
        if (attempt >= 1) throw e;
        return new Promise(function (ok) { setTimeout(ok, 500); }).then(function () { return match(attempt + 1); });
      });
    }
    chain = chain.then(function () { return match(0); }).then(function (data) {
      var tokens = scaleTokens(data.tokens || [], s);
      pending.push({ id: id, coverage: data.coverage, notes: notesOf(data.tokens || []) });
      send({ type: "sb.started", id: id });
      if (tokens.length) player.push(tokens);
    }).catch(function (e) {
      send({ type: "sb.error", id: id, message: (e && e.message) || "σφάλμα" });
    });
  }

  // The player has no "finished" callback; it goes idle when its queue is empty.
  setInterval(function () {
    if (!pending.length || player.running || player.queue.length) return;
    pending.splice(0).forEach(function (p) { send({ type: "sb.done", id: p.id, coverage: p.coverage, notes: p.notes }); });
  }, 200);

  window.addEventListener("message", function (e) {
    if (ALLOWED.indexOf(e.origin) < 0 || e.source !== window.parent) return;
    parentOrigin = e.origin;
    var m = e.data || {};
    if (m.type === "sb.sign") sign(m.id, m.text, m.speed);
    else if (m.type === "sb.stop") {
      player.clear();
      pending.splice(0).forEach(function (p) {
        send({ type: "sb.done", id: p.id, coverage: p.coverage, notes: p.notes });
      });
    } else if (m.type === "sb.live") {
      if (m.on) startLive(typeof m.vocab === "string" ? m.vocab.slice(0, 400) : "");
      else stopLive(false);
    } else if (m.type === "sb.settings") {
      if (m.speed > 0) settings.speed = Math.max(0.5, Math.min(2, Number(m.speed)));
      if (typeof m.captions === "boolean") settings.captions = m.captions;
      if (m.avatar === "none") { player.disableAvatar(); send({ type: "sb.avatar", ok: true, avatar: "none" }); }
      else if (typeof m.avatar === "string" && /^\/avatars\/(user\/)?[\w\-]+\.vrm$/.test(m.avatar)) {
        // A character that fails to load keeps the one already on screen (the default): report it, never go blank.
        var want = m.avatar;
        player.enableAvatar(want).then(function () { send({ type: "sb.avatar", ok: true, avatar: want }); })
          .catch(function (err) { send({ type: "sb.avatar", ok: false, avatar: want, message: String((err && err.message) || err) }); });
      }
    } else if (m.type === "sb.hello") send({ type: "sb.ready" });
  });

  window.addEventListener("pagehide", function () { stopLive(true); });
  window.addEventListener("beforeunload", function () { stopLive(true); });

  fetch("/api/avatars").then(function (r) { return r.json(); }).then(function (list) {
    // The default character only (own uploaded characters are used when the parent asks for one).
    var avMatch = window.parent === window && /[?&]avatar=([\w\-]+)/.exec(location.search);
    var wanted = avMatch && (list || []).find(function (a) { return a.id === avMatch[1] || a.name === avMatch[1]; });
    var def = wanted || (list || []).filter(function (a) { return !a.custom; })[0];
    return def ? player.enableAvatar(def.url) : null;
  }).catch(function () { /* cards and clips still work without the character */ }).then(function () {
    // The parent may not have sent anything yet: announce to every allowed origin; only the real parent receives it.
    var from = "";
    try { from = document.referrer ? new URL(document.referrer).origin : ""; } catch (e) {}
    (ALLOWED.indexOf(from) >= 0 ? [from] : ALLOWED).forEach(function (o) {
      try { window.parent.postMessage({ type: "sb.ready" }, o); } catch (e) {}
    });
    // Test aid (rendering checks, tools/render_sign): /embed?play=<text> signs that text once, on its own. Only text
    // already in this page's own address; nothing is sent anywhere but this server's /api/match.
    var play = /[?&]play=([^&]*)/.exec(location.search);
    if (play && window.parent === window) sign("selftest", decodeURIComponent(play[1].replace(/\+/g, " ")).slice(0, 200), 1);
  });
})();
