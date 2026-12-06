// Plays a queue of sign tokens: a video clip, a gloss card (sign known, no clip yet),
// or fingerspelled letters. Shared by the web page and the Chrome extension.
const sbSleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ---- Keeping up with the speaker --------------------------------------------------------------
// How far behind we are is measured in TIME, not in number of signs: one spelled
// "γαστρεντερολόγος" takes as long as twelve signs. The pace numbers are the ones this player
// really uses (tools/benchmark.py copies them). The answer to being late is a ladder, mildest first:
//   relaxed   normal pace
//   hurry     signs a bit faster, holds and pauses halved, words of 7+ letters we can only spell are
//             SHOWN as text (a caption) instead
//   caption   signs faster, no holds; every word we can only spell is shown as a caption
//   (measured on two real lectures, 15/11: captioning only 6+ letter words at the last step still
//   dropped 38-51% of the words; this ladder drops about 5%)
//   drop      only past that: whole old sentences are skipped - never part of one, so a "not"
//             is never separated from its verb. Letters are never rushed past 1.2x (unreadable).
const SB_LETTER_MS = 850, SB_FIRST_LETTER_MS = 450, SB_REPEAT_MS = 220, SB_SPELL_MAX = 1.2;
const SB_SIGN_MS = 1200, SB_CARD_MS = 900;
// Most recorded signs are ISOLATED (citation) forms; the server cuts their preparation and retraction
// (server/clipprep.py) and gives each token its in-sentence tempo: 1.3 for an isolated recording (ASL dialogue signs
// are 24.6-44.6 % shorter than in isolation; motion capture, Neidle et al.), 1.0 for a sign cut out of a continuous
// sentence. Catching up never takes a sign past SB_SIGN_SPEED_MAX (the largest measured reduction).
// Letters and captions keep their own pace.
const SB_SIGN_SPEED_MAX = 1.8;
// A recorded sign shorter than this is slowed to it and its last pose held briefly, so it can be seen before the
// hands travel on (was 800 ms before strokes were trimmed; the hands' travel is added by the avatar on top).
// Not at the catch-up level 2.
const SB_MIN_SIGN_MS = 500, SB_SHORT_HOLD_MS = 150, SB_MIN_SPEED = 0.5;
// The avatar travels between two signs (motion.js transitionDuration: 0.12-0.68 s by distance); typical 0.3 s.
// It is real time on screen, so it counts towards how far behind we are.
const SB_TRANSITION_MS = 300;

// Speed and extra hold for a recorded sign of `ms` at the ladder speed `speed`.
function sbSignTiming(ms, speed, step, tempo = 1) {
  const sp = Math.min(SB_SIGN_SPEED_MAX, speed * (tempo || 1));
  if (step.level >= 2 || !(ms > 0) || ms / sp >= SB_MIN_SIGN_MS) return { speed: sp, hold: 0 };
  return { speed: Math.max(SB_MIN_SPEED, ms / SB_MIN_SIGN_MS), hold: SB_SHORT_HOLD_MS };
}
const SB_CATCHUP = {
  relaxed: 2500,        // ms of signing still waiting, up to which nothing changes
  hurry: 5500,          // up to this: level 1
  drop: 16000,          // past this: old segments are condensed to visible catch-up captions ...
  keep: 8000,           // ... until no more than this is left
  captionMs: 700,       // single captioned word
  groupBase: 380,       // multi-word caption phrase: min(groupCap, groupBase + groupPer * n) / speed
  groupPer: 140,
  groupCap: 1050,
};
const SB_STEPS = [
  { level: 0, speed: 1, prosody: 1, captionFrom: null },   // captionFrom: spelled words this long or
  { level: 1, speed: 1.3, prosody: 0.5, captionFrom: 7 },   // longer are captioned (null = never)
  { level: 2, speed: 1.6, prosody: 0, captionFrom: 1 },
];

function sbSpelled(t) {
  // what the player will spell: an unknown word, or a known sign with nothing recorded
  return !(t.type === "sign" && (t.pose || t.clip)) && (t.letters || []).length > 0;
}

function sbCaptioned(t, step) {
  return step.captionFrom != null && sbSpelled(t) && t.letters.length >= step.captionFrom;
}

function sbIsCaption(t, step) {
  return t.type === "caption" || sbCaptioned(t, step);
}

function sbCaptionGroupMs(count, step = SB_STEPS[0]) {
  const base = count <= 1 ? SB_CATCHUP.captionMs : Math.min(SB_CATCHUP.groupCap, SB_CATCHUP.groupBase + SB_CATCHUP.groupPer * count);
  return base / step.speed;
}

function sbSpellMs(letters, speed = 1) {
  const sp = Math.min(speed, SB_SPELL_MAX);
  let ms = 0, prev = null;
  letters.forEach((L, i) => {
    ms += (SB_LETTER_MS + (i === 0 ? SB_FIRST_LETTER_MS : 0)) / sp;
    if (prev !== null && prev === L.ch) ms += SB_REPEAT_MS;
    prev = L.ch;
  });
  return ms;
}

// One token's playing time under a given step of the ladder.
function sbTokenMs(t, step = SB_STEPS[0]) {
  const speed = step.speed * (t.rate || 1);
  if (t.type === "uncertain") return 450 / speed + ((t.pause || 0) * step.prosody) / speed;
  if (t.type === "caption") return SB_CATCHUP.captionMs / speed + ((t.pause || 0) * step.prosody) / speed;
  let ms;
  if (sbSpelled(t)) {
    ms = sbCaptioned(t, step) ? SB_CATCHUP.captionMs / speed : sbSpellMs(t.letters, speed);
  } else if (t.type === "sign" && (t.pose || t.clip)) {
    const raw = t.ms || SB_SIGN_MS, tm = t.pose ? sbSignTiming(raw, speed, step, t.tempo) : { speed, hold: 0 };
    ms = raw / tm.speed + tm.hold + (t.pose ? SB_TRANSITION_MS : 0);
  }
  else ms = SB_CARD_MS / speed;
  return ms + ((t.hold || 0) + (t.pause || 0)) * step.prosody / speed;
}

// How much signing is waiting, at normal pace.
function sbLag(tokens) {
  return tokens.reduce((a, t) => a + sbTokenMs(t), 0);
}

function sbCatchUpStep(lagMs) {
  return lagMs > SB_CATCHUP.hurry ? SB_STEPS[2] : lagMs > SB_CATCHUP.relaxed ? SB_STEPS[1] : SB_STEPS[0];
}

// Past SB_CATCHUP.drop: trim whole old segments (one segment = one piece of speech the server sent),
// oldest first, until at most SB_CATCHUP.keep is left. Returns trimmed tokens so the player shows
// every trimmed content word as a visible caption (zero silent drops). Never touched: the rest of
// the segment being signed right now ("δεν" must keep its verb) and the newest segment.
// Condensing: what a human interpreter does under time pressure (omission of redundant material; Napier 2004,
// Heyerick 2021 - research/PLAN.md). A sign the server marked "key" (negation, question word, number, lecture term)
// is never condensed. Two places:
//  - continuously, at the top step of the ladder: a sign that repeats one signed a moment ago (given information,
//    the last 12 signs) is shown as a caption instead (sbCondensable);
//  - in bulk, before whole pieces of speech are dropped: the signs that carry least become captions - repeats first,
//    then the others, oldest first - but ONLY if that alone brings the delay back under the "keep" mark; otherwise
//    nothing is condensed and pieces are dropped as before (condensing a piece that is then dropped helps no one).
//    A sign nobody said (a pronoun the grammar rules added, word "") is left out instead of captioned.
function sbSigned(t) { return t.type === "sign" && !!(t.pose || t.clip); }
function sbCondensable(t, step, recent = []) {
  return step.level >= 2 && sbSigned(t) && !t.key && !!t.word && recent.includes(t.id);
}
function sbAsCaption(t) { return { ...t, type: "caption", reason: "catchup", condensed: true, pose: null, clip: null }; }
function sbCondense(kept, q, recent = []) {
  if (sbLag(kept.concat(q)) <= SB_CATCHUP.drop) return { q, condensed: 0 };
  const seen = new Set(recent), given = [];
  for (const t of kept) if (sbSigned(t)) seen.add(t.id);
  q.forEach((t, i) => { given[i] = seen.has(t.id); if (sbSigned(t)) seen.add(t.id); });
  const order = q.map((t, i) => i).filter((i) => sbSigned(q[i]) && !q[i].key)
    .sort((a, b) => (given[b] - given[a]) || a - b);
  const out = q.slice();
  let condensed = 0;
  for (const i of order) {
    out[i] = out[i].word ? sbAsCaption(out[i]) : null;
    condensed++;
    if (sbLag(kept.concat(out.filter(Boolean))) <= SB_CATCHUP.keep) return { q: out.filter(Boolean), condensed };
  }
  return { q, condensed: 0 };                           // not enough on its own: leave the signs, drop pieces instead
}

function sbTrim(queue, playingSeg = null, recent = []) {
  const front = queue.findIndex((t) => t.seg !== playingSeg);
  if (front < 0) return { queue, dropped: 0, droppedTokens: [], condensed: 0 };
  const kept = queue.slice(0, front);
  let { q, condensed } = sbCondense(kept, queue.slice(front), recent), dropped = 0;
  const droppedTokens = [];
  while (sbLag(kept.concat(q)) > SB_CATCHUP.drop) {
    const seg = q[0].seg;
    const n = q.findIndex((t) => t.seg !== seg);
    if (n < 0) break;                                   // only the newest segment is left
    dropped += n;
    droppedTokens.push(...q.slice(0, n));
    q = q.slice(n);
    if (sbLag(kept.concat(q)) <= SB_CATCHUP.keep) break;
  }
  return { queue: kept.concat(q), dropped, droppedTokens, condensed };
}

// What the label under the character says: the word, and the English the speaker actually used, if any.
function sbWordLabel(t) { return t.heard ? `${t.heard} → ${t.word}` : t.word; }

function sbCard(kind, big, small) {
  const d = document.createElement("div");
  d.className = `sb-card sb-${kind}`;
  const b = document.createElement("div");
  b.className = "sb-big";
  b.textContent = big;
  d.append(b);
  if (small) {
    const s = document.createElement("div");
    s.className = "sb-small";
    s.textContent = small;
    d.append(s);
  }
  return d;
}

class SignPlayer {
  constructor(stage, label, base = "") {
    this.stage = stage;
    this.label = label;
    this.base = base.replace(/\/$/, "");
    this.queue = [];
    this.running = false;
    this.generation = 0;
    this.segments = 0;  // each push() is one piece of speech; catching up skips whole ones (sbTrim)
    this.skipped = 0;
    this.avatar = null;
    this.overlay = stage;
    this.poseCache = new Map();
    this.idle();
  }

  // Character mode: a 3D signing character (needs avatar.bundle.js).
  async enableAvatar(modelUrl) {
    if (!this.avatar) {
      const host = document.createElement("div");
      host.className = "sb-avatar";
      this.overlay = document.createElement("div");
      this.overlay.className = "sb-overlay";
      this.stage.classList.add("sb-has-avatar");
      this.stage.replaceChildren(host, this.overlay);
      this.avatar = new window.SignAvatar(host);
    }
    await this.avatar.load(this.url(modelUrl));
    this.idle();
  }

  disableAvatar() {
    if (!this.avatar) return;
    this.avatar.renderer.setAnimationLoop(null);
    this.avatar.renderer.dispose();
    this.avatar = null;
    this.overlay = this.stage;
    this.stage.classList.remove("sb-has-avatar");
    this.idle();
  }

  url(u) {
    return /^(blob:|https?:|data:)/.test(u) ? u : this.base + u;
  }

  // A failed download is NOT remembered (one network hiccup used to silence that word until a reload): the
  // next request tries again; one quick retry here covers a SignBridge restart.
  async loadPose(u) {
    if (!this.poseCache.has(u)) {
      const get = () => fetch(this.url(u)).then((r) => (r.ok ? r.json() : null)).catch(() => null);
      const p = get().then((d) => d || new Promise((ok) => setTimeout(ok, 400)).then(get)).then((d) => {
        if (!d) this.poseCache.delete(u);
        return d;
      });
      this.poseCache.set(u, p);
    }
    return this.poseCache.get(u);
  }

  // Start downloading every sign of a sentence as soon as it arrives, so the first sign doesn't pause.
  prefetch(tokens) {
    for (const t of tokens || []) {
      if (t && t.type === "sign" && t.pose) this.loadPose(t.pose);
      for (const L of (t && t.letters) || []) if (L && L.pose) this.loadPose(L.pose);
    }
  }

  push(tokens) {
    if (!tokens || !tokens.length) return;
    if (this.avatar) this.prefetch(tokens);
    const seg = ++this.segments;
    this.queue.push(...tokens.map((t) => ({ ...t, seg })));
    const { queue, dropped, droppedTokens } = sbTrim(this.queue, this.playingSeg, this.recentSigns || []);
    this.queue = queue;
    if (dropped) {
      this.skipped += dropped;
      const words = (droppedTokens || []).map((t) => t.heard || t.word || "").filter(Boolean).join(" ");
      this.lastCatchUpCaption = words;
      this.label.textContent = words ? `Υπότιτλοι (προσπέραση): ${words}` : `… παραλείφθηκαν ${dropped} λέξεις`;
    }
    if (!this.running) this.run();
  }

  clear() {
    this.queue = [];
    this.generation++;
    this.running = false;
    if (this.avatar) this.avatar.stop();
    this.idle();
  }

  show(el) {
    this.overlay.replaceChildren(...(el ? [el] : []));
  }

  idle() {
    this.show(this.avatar ? null : sbCard("idle", "✋", "Αναμονή για ομιλία…"));
    this.label.textContent = "";
  }

  async run() {
    this.running = true;
    const gen = this.generation;
    while (this.queue.length && gen === this.generation) {
      const step = sbCatchUpStep(sbLag(this.queue));  // how far behind, with this token included
      let token = this.queue.shift();
      this.step = step;
      this.playingSeg = token.seg;
      const recent = (this.recentSigns = this.recentSigns || []);
      if (sbCondensable(token, step, recent)) token = sbAsCaption(token);
      if (sbSigned(token) && !sbIsCaption(token, step)) { recent.push(token.id); if (recent.length > 12) recent.shift(); }
      if (sbIsCaption(token, step)) {
        const group = [token];
        while (this.queue.length && this.queue[0].seg === token.seg &&
               (sbIsCaption(this.queue[0], step) || sbCondensable(this.queue[0], step, recent))) {
          const n = this.queue.shift();
          group.push(sbCondensable(n, step, recent) ? sbAsCaption(n) : n);
        }
        if (group.length > 1) {
          await this.playCaptionGroup(group, step, gen);
          continue;
        }
      }
      await this.perform(token, step, gen);
    }
    if (gen === this.generation) {
      this.running = false;
      if (this.avatar) { this.avatar.setNonManual(null); (this.avatar.relax || this.avatar.rest).call(this.avatar); }
      this.idle();
    }
  }

  async playCaptionGroup(group, step, gen) {
    if (gen !== this.generation) return;
    if (this.avatar) (this.avatar.relax || this.avatar.rest).call(this.avatar);
    const text = group.map((t) => t.heard || t.word || "").filter(Boolean).join(" ");
    this.label.textContent = `${text} · υπότιτλος`;
    this.show(sbCard("caption", text, "υπότιτλος"));
    await sbSleep(sbCaptionGroupMs(group.length, step));
  }

  // Sentence-level timing that the server worked out from the punctuation: how long this
  // sign is held, how long the hands rest afterwards, and whether the brows/head carry a
  // grammatical marker (question, negation, topic). See server/prosody.py.
  async perform(t, step, gen) {
    const speed = step.speed * (t.rate || 1);
    const hold = (t.hold || 0) * step.prosody, pause = (t.pause || 0) * step.prosody;
    if (this.avatar) this.avatar.setNonManual(t.nm);
    await this.play(t, speed, gen, step);
    if (gen !== this.generation) return;
    if (hold && this.avatar) {
      this.avatar.restAt = performance.now() + hold; // keep the final pose, do not glide away yet
      await sbSleep(hold / speed);
    } else if (hold) await sbSleep(hold / speed);
    if (gen !== this.generation) return;
    if (t.pause) {
      if (this.avatar) this.avatar.setNonManual(null); // the marker is released at the boundary
      if (pause) await sbSleep(pause / speed);
    }
  }

  async play(t, speed, gen, step = SB_STEPS[0]) {
    if (gen !== this.generation) return;
    // 0a) a likely misheard non-word (no lemma, not in library, not a name/number): brief '?' mark, never signed (R0-1)
    if (t.type === "uncertain") {
      if (this.avatar) (this.avatar.relax || this.avatar.rest).call(this.avatar);
      this.label.textContent = "? · ασαφής λέξη";
      this.show(sbCard("uncertain", t.mark || "?", "ασαφής λέξη"));
      await sbSleep(450 / speed);
      return;
    }
    // 0) a word the character can't sign honestly (an English term or acronym it doesn't know): shown as text,
    //    briefly, instead of spelling letters it has no handshape for (server/wordpolicy.py)
    if (t.type === "caption") {
      if (this.avatar) (this.avatar.relax || this.avatar.rest).call(this.avatar);
      const whyLabels = { acronym: "ακρωνύμιο", english: "αγγλικός όρος", number: "αριθμός", code: "κωδικός", catchup: "υπότιτλος" };
      const why = whyLabels[t.reason] || "αγγλικός όρος";
      this.label.textContent = `${t.word} · ${why}`;
      this.show(sbCard("caption", t.word, why));
      await sbSleep(SB_CATCHUP.captionMs / speed);
      return;
    }
    // 1) the character performs a recorded sign
    if (this.avatar && t.type === "sign" && t.pose) {
      const clip = await this.loadPose(t.pose);
      if (clip && gen === this.generation) {
        this.label.textContent = sbWordLabel(t);
        this.show(sbCard("gloss", t.gloss, ""));
        const tm = sbSignTiming(1000 * clip.frames.length / (clip.fps || 25), speed, step, clip.tempo || t.tempo);
        await this.avatar.play(clip, tm.speed);
        if (tm.hold && gen === this.generation) {
          this.avatar.restAt = performance.now() + tm.hold;  // a short sign keeps its last pose a moment
          await sbSleep(tm.hold);
        }
        return;
      }
    }
    // 2) a video clip of a real signer
    if (t.type === "sign" && t.clip) {
      this.label.textContent = sbWordLabel(t);
      const v = document.createElement("video");
      v.className = "sb-clip";
      v.muted = true;
      v.playsInline = true;
      v.autoplay = true;
      v.defaultPlaybackRate = speed;
      v.playbackRate = speed;
      v.src = this.url(t.clip);
      this.show(v);
      await new Promise((resolve) => {
        v.onended = resolve;
        v.onerror = resolve;
        setTimeout(resolve, 6000);
      });
      return;
    }
    if (this.avatar) (this.avatar.relax || this.avatar.rest).call(this.avatar); // no recording: character relaxes, bubble shows the word
    // 3) known sign without a recording yet: word card (speech bubble in character mode).
    //    With the character on, it fingerspells the word instead, so the hands never just stand still.
    if (t.type === "sign" && !(this.avatar && t.letters && t.letters.some((L) => L.pose))) {
      this.label.textContent = t.word;
      this.show(sbCard("gloss", t.gloss, "νόημα · χωρίς εγγραφή ακόμα"));
      await sbSleep(900 / speed);
      return;
    }
    // 4) unknown word (or a known sign with no recording): fingerspelling - or, when far behind the
    //    speaker, a long word is shown as a caption instead (sbCatchUpStep)
    if (sbCaptioned(t, step)) {
      if (this.avatar) (this.avatar.relax || this.avatar.rest).call(this.avatar);
      this.label.textContent = `${t.word} · υπότιτλος (για να προλάβει)`;
      this.show(sbCard("caption", t.word.toUpperCase(), ""));
      await sbSleep(SB_CATCHUP.captionMs / speed);
      return;
    }
    this.label.textContent = `${t.word} · δακτυλοσυλλαβισμός`;
    // Clear spelling: every letter gets time to MOVE into shape and then HOLD it, at a pace that does not speed up
    // with the backlog (a rushed letter is an unreadable letter). Repeated letters open the fingers in between.
    const sp = Math.min(speed, 1.2);
    let prevCh = null;
    if (this.avatar) {
      this.avatar.easeBase = 0.0002;
      if (this.avatar.spellMode) this.avatar.spellMode(true); // move in on the hand, and keep the arm up
    }
    for (const [li, L] of t.letters.entries()) {
      if (gen !== this.generation) break;
      const clip = this.avatar && L.pose ? await this.loadPose(L.pose) : null;
      if (clip && prevCh !== null && prevCh === L.ch) { this.avatar.relaxFingers(); await sbSleep(220); }
      prevCh = L.ch;
      if (L.img && !clip) {
        const img = new Image();
        img.className = "sb-letter-img";
        img.src = this.url(L.img);
        this.show(img);
      } else {
        this.show(sbCard("letter", L.ch, ""));
      }
      if (clip) {
        const ms = (850 + (li === 0 ? 450 : 0)) / sp; // first letter: the arm also has to rise
        const n = Math.max(1, Math.round((ms / 1000) * 25));
        await this.avatar.play({ ...clip, fps: 25, frames: Array(n).fill(clip.frames[0]) }, 1, 0);
      } else await sbSleep(700 / sp);
    }
    if (this.avatar) {
      this.avatar.easeBase = 0;
      if (this.avatar.spellMode) this.avatar.spellMode(false);
    }
  }
}

// Streams live audio to the server like WhisperLive does: raw 16 kHz mono 16-bit PCM over a
// WebSocket (no audio files, nothing to decode). The server answers with
// {type:"final", segment}, {type:"partial", text} and {type:"status", text}.
class LiveStream {
  constructor(stream, serverUrl, on) {
    this.stream = stream;
    // on.record: ask the server to keep a transcript (audit S1 - off unless the user ticks it)
    // on.vocab: the lecture's own terms (platform /api/lessons/{id}/terms) so the recogniser spells them right
    const q = [];
    if (on.record) q.push("record=1");
    if (on.vocab) q.push("vocab=" + encodeURIComponent(String(on.vocab).slice(0, 400)));
    this.url = serverUrl.replace(/\/$/, "").replace(/^http/, "ws") + "/ws/live" + (q.length ? "?" + q.join("&") : "");
    this.on = on; // { final(segment), partial(text), status(text), level(0..1), error(msg) }
  }
  start() {
    this.ws = new WebSocket(this.url);
    this.ws.binaryType = "arraybuffer";
    this.ws.onmessage = (e) => {
      const m = JSON.parse(e.data);
      if (m.type === "final") this.on.final?.(m.segment);
      else if (m.type === "partial") this.on.partial?.(m.text, m.stable || "");
      else if (m.type === "status") this.on.status?.(m.text, m);
    };
    this.ws.onerror = () => this.on.error?.("Δεν υπάρχει σύνδεση με τον server (ws).");
    this.ws.onclose = () => this.active && this.on.error?.("Η σύνδεση με τον server έκλεισε.");
    // Chrome resamples the input to 16 kHz for us.
    this.ctx = new AudioContext({ sampleRate: 16000 });
    const src = this.ctx.createMediaStreamSource(new MediaStream(this.stream.getAudioTracks()));
    this.proc = this.ctx.createScriptProcessor(4096, 1, 1);
    this.proc.onaudioprocess = (e) => {
      const f = e.inputBuffer.getChannelData(0);
      let sum = 0;
      const pcm = new Int16Array(f.length);
      for (let i = 0; i < f.length; i++) {
        const v = Math.max(-1, Math.min(1, f[i]));
        pcm[i] = v * 32767;
        sum += v * v;
      }
      this.on.level?.(Math.min(1, Math.sqrt(sum / f.length) * 8));
      if (this.ws.readyState === 1) this.ws.send(pcm.buffer);
    };
    src.connect(this.proc);
    this.proc.connect(this.ctx.destination); // outputs silence; needed so the processor runs
    this.active = true;
  }
  stop() {
    this.active = false;
    this.proc?.disconnect();
    this.ctx?.close();
    this.ws?.close();
  }
}
