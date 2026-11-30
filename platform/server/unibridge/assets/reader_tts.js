/* StudentBridge reader: read-aloud engine (no libraries; inlined into every ClearNotes page, also works from a file).
   Pure parts (sentence splitting, voice choice, the player) are exported for tests; reader.js wires them to the DOM.
   Privacy (principle 2, docs/PRINCIPLES.md): only voices that run ON this computer (voice.localService) are used. Online voices
   (e.g. "Google ελληνικά", Edge "Online (Natural)") send the text to a company's server, so they are never picked. */
(function (root) {
  "use strict";

  var MAX_CHUNK = 220;   // long utterances get cut off by some engines (Chrome/Windows): split before that

  /* Split a long sentence at the strongest break that keeps pieces under max characters. */
  function splitLong(text, max) {
    max = max || MAX_CHUNK;
    text = String(text || "").replace(/\s+/g, " ").trim();
    if (!text) return [];
    if (text.length <= max) return [text];
    var out = [], rest = text;
    while (rest.length > max) {
      var cut = -1, seps = [/[;·:]\s/g, /,\s/g, /\s[-–—]\s/g, /\s/g];
      for (var k = 0; k < seps.length && cut < 0; k++) {
        var m, best = -1, re = seps[k];
        re.lastIndex = 0;
        while ((m = re.exec(rest)) && m.index < max) { if (m.index > max * 0.35) best = m.index + 1; }
        cut = best;
      }
      if (cut < 0) cut = max;
      out.push(rest.slice(0, cut).trim());
      rest = rest.slice(cut).trim();
    }
    if (rest) out.push(rest);
    return out;
  }

  function isGreek(v) { return !!v && /^el([-_]|$)/i.test(v.lang || ""); }
  function isLocal(v) { return !!v && v.localService !== false; }

  /* Voices this page may use, Greek first. Online voices are left out (privacy). */
  function usableVoices(voices) {
    var local = (voices || []).filter(isLocal);
    return local.filter(isGreek).concat(local.filter(function (v) { return !isGreek(v); }));
  }

  /* Pick the voice: the saved one if still there, else the first local Greek voice, else null. */
  function chooseVoice(voices, savedURI) {
    var list = usableVoices(voices);
    if (savedURI) {
      var saved = list.filter(function (v) { return v.voiceURI === savedURI; })[0];
      if (saved) return saved;
    }
    return list.filter(isGreek)[0] || null;
  }

  /* What to tell the reader about the voice situation. */
  function voiceStatus(voices, hasServerVoice) {
    var all = voices || [];
    var localGreek = all.filter(function (v) { return isGreek(v) && isLocal(v); }).length;
    var onlineGreek = all.filter(function (v) { return isGreek(v) && !isLocal(v); }).length;
    var tip = "Windows: Ρυθμίσεις › Ώρα και γλώσσα › Ομιλία › Προσθήκη φωνών › Ελληνικά. " +
      "Mac: Ρυθμίσεις συστήματος › Προσβασιμότητα › Εκφώνηση › Φωνή συστήματος › Ελληνικά. Μετά άνοιξε ξανά τη σελίδα.";
    if (localGreek) return {engine: "system", text: "", tip: ""};
    if (hasServerVoice) return {engine: "server", text: "", tip: ""};
    if (onlineGreek) return {engine: all.some(isLocal) ? "system" : null, tip: tip,
      text: "Η μόνη ελληνική φωνή είναι online (στέλνει το κείμενο στο διαδίκτυο), γι' αυτό δεν χρησιμοποιείται."};
    if (all.some(isLocal)) return {engine: "system", tip: tip, text: "Δεν υπάρχει ελληνική φωνή σε αυτόν τον υπολογιστή."};
    return {engine: null, tip: tip, text: "Ο περιηγητής δεν έχει φωνή για ανάγνωση φωναχτά."};
  }

  /* The player. items: [{text, el?, section}]; engine: {speak(text, opts, done), cancel()}.
     done(err) must be called once when the piece ends. Pause = stop the engine and remember the place; resume says
     the current piece again (pause/resume of speechSynthesis is unreliable across browsers). */
  function createPlayer(engine, hooks) {
    hooks = hooks || {};
    var items = [], i = 0, state = "idle", token = 0, rate = 1, voice = null;

    function emit() { if (hooks.onState) hooks.onState({state: state, index: i, total: items.length, item: items[i] || null}); }
    function say() {
      if (i >= items.length) { finish(); return; }
      var my = ++token, it = items[i];
      state = "playing"; emit();
      engine.speak(it.text, {rate: rate, voice: voice}, function (err) {
        if (my !== token || state !== "playing") return;      // cancelled, paused or moved on: ignore
        if (err && hooks.onError) hooks.onError(err);
        if (err && err.fatal) { stop(); return; }
        i++; say();
      });
    }
    function finish() { token++; state = "idle"; i = 0; emit(); if (hooks.onEnd) hooks.onEnd(); }
    function stop() { token++; engine.cancel(); state = "idle"; emit(); }
    var api = {
      load: function (list, start) { stop(); items = list || []; i = Math.max(0, Math.min(items.length - 1, start || 0)); emit(); },
      play: function (start) {
        if (!items.length) return;
        if (typeof start === "number") i = Math.max(0, Math.min(items.length - 1, start));
        token++; engine.cancel(); say();
      },
      pause: function () { if (state !== "playing") return; token++; engine.cancel(); state = "paused"; emit(); },
      resume: function () { if (state === "paused") { say(); } },
      toggle: function () { if (state === "playing") api.pause(); else if (state === "paused") api.resume(); else api.play(); },
      stop: stop,
      seek: function (n) {
        if (!items.length) return;
        i = Math.max(0, Math.min(items.length - 1, n));
        if (state === "playing") { token++; engine.cancel(); say(); } else emit();
      },
      next: function () { api.seek(i + 1); },
      prev: function () { api.seek(i - 1); },
      /* first item of the next/previous section (or the start of this one, if we are past its first piece) */
      nextSection: function () {
        var s = items[i] && items[i].section;
        for (var k = i + 1; k < items.length; k++) if (items[k].section !== s) return api.seek(k);
      },
      prevSection: function () {
        var s = items[i] && items[i].section, k = i;
        while (k > 0 && items[k - 1].section === s) k--;
        if (k === i && k > 0) { s = items[k - 1].section; k--; while (k > 0 && items[k - 1].section === s) k--; }
        api.seek(k);
      },
      seekSection: function (sec) {
        for (var k = 0; k < items.length; k++) if (items[k].section === sec) return api.seek(k);
      },
      setRate: function (r) { rate = Math.max(0.5, Math.min(2, Number(r) || 1)); },
      setVoice: function (v) { voice = v || null; },
      get state() { return state; },
      get index() { return i; },
      get total() { return items.length; },
    };
    return api;
  }

  var api = {splitLong: splitLong, usableVoices: usableVoices, chooseVoice: chooseVoice, voiceStatus: voiceStatus,
    createPlayer: createPlayer, isGreek: isGreek, isLocal: isLocal, MAX_CHUNK: MAX_CHUNK};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.UBSpeech = api;
})(typeof window !== "undefined" ? window : this);
