// "Phone as camera" for the PC pages. Shows a QR code; the phone opens /phone on this server,
// films, and streams the video here over WebRTC (same Wi-Fi, no internet needed).
//
//   mountPhoneCamera(hostElement, { onStream(stream) })
//
// The page decides what to do with the stream (hand tracking in fingerspell, recording in recorder).

const STYLE = `
.pc-btn { background: var(--line, #262c35); color: var(--text, #e8ecf1); border: 0; padding: 8px 14px; border-radius: 8px; cursor: pointer; font: inherit; }
.pc-btn.on { background: var(--accent, #3fb68b); color: #062016; font-weight: 600; }
.pc-back { position: fixed; inset: 0; background: #000a; display: flex; align-items: center; justify-content: center; z-index: 50; padding: 16px; }
.pc-card { background: var(--panel, #161a20); color: var(--text, #e8ecf1); border-radius: 14px; max-width: 460px; width: 100%; padding: 20px; max-height: 94vh; overflow: auto; }
.pc-card h3 { margin: 0 0 10px; }
.pc-card ol { margin: 10px 0; padding-left: 20px; color: var(--muted, #8c97a6); font-size: 14px; }
.pc-card li { margin: 5px 0; }
.pc-qr { background: #fff; border-radius: 10px; padding: 8px; width: 230px; height: 230px; margin: 10px auto; display: block; }
.pc-url { word-break: break-all; font-size: 12px; color: var(--muted, #8c97a6); text-align: center; user-select: all; }
.pc-state { margin: 12px 0 4px; padding: 10px 12px; border-radius: 10px; background: var(--bg, #0b0d10); font-size: 14px; }
.pc-state.ok { color: var(--accent, #3fb68b); }
.pc-state.bad { color: #ff6b6b; }
.pc-row { display: flex; gap: 8px; justify-content: flex-end; margin-top: 12px; }
`;

export class PhoneCamera {
  constructor({ onStream, onState }) {
    this.onStream = onStream;
    this.onState = onState || (() => {});
    this.room = null;
    this.since = 0;
    this.gen = null;
    this.pc = null;
    this.pendingIce = [];
    this.timer = null;
    this.alive = false;
  }

  // Creates a pairing code. Returns { url, urls }.
  async open() {
    if (this.alive) return this.info;
    const r = await fetch("/api/signal/new", { method: "POST" });
    if (!r.ok) {
      let detail = r.statusText;
      try { detail = (await r.json()).detail || detail; } catch {}
      throw new Error(detail);
    }
    this.info = await r.json();
    this.room = this.info.room;
    this.since = 0;
    this.alive = true;
    this.onState("waiting");
    this.poll();
    return this.info;
  }

  close() {
    this.alive = false;
    clearTimeout(this.timer);
    this.pc?.close();
    this.pc = null;
    this.room = null;
  }

  async poll() {
    if (!this.alive) return;
    try {
      const r = await fetch(`/api/signal/${this.room}/pc?since=${this.since}`);
      if (r.ok) {
        const j = await r.json();
        this.since = j.next;
        for (const m of j.messages) await this.handle(m);
      }
    } catch { /* server hiccup: try again */ }
    this.timer = setTimeout(() => this.poll(), 400);
  }

  send(msg) {
    return fetch(`/api/signal/${this.room}/phone`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(msg),
    }).catch(() => {});
  }

  async handle(m) {
    if (m.type === "hello") this.onState("page-open", m.ua);
    else if (m.type === "bye") { this.pc?.close(); this.pc = null; this.onState("closed"); }
    else if (m.type === "offer") await this.answer(m);
    else if (m.type === "ice" && m.gen === this.gen) {
      if (this.pc && this.pc.remoteDescription) await this.pc.addIceCandidate(m.candidate).catch(() => {});
      else this.pendingIce.push(m.candidate);
    }
  }

  async answer(m) {
    this.pc?.close();
    this.gen = m.gen;
    this.pendingIce = [];
    const pc = (this.pc = new RTCPeerConnection({ iceServers: [] }));
    const my = m.gen;
    this.onState("connecting");
    pc.onicecandidate = (e) => { if (e.candidate) this.send({ type: "ice", gen: my, candidate: e.candidate.toJSON() }); };
    pc.ontrack = (e) => {
      try { e.receiver.jitterBufferTarget = 0; } catch {}  // lowest delay on a local network
      this.onStream(e.streams[0] || new MediaStream([e.track]));
    };
    pc.onconnectionstatechange = () => {
      if (this.pc !== pc) return;
      if (pc.connectionState === "connected") this.onState("connected");
      else if (pc.connectionState === "failed") this.onState("failed");
      else if (pc.connectionState === "disconnected") this.onState("disconnected");
    };
    await pc.setRemoteDescription({ type: "offer", sdp: m.sdp });
    for (const c of this.pendingIce.splice(0)) await pc.addIceCandidate(c).catch(() => {});
    const answer = await pc.createAnswer();
    await pc.setLocalDescription(answer);
    await this.send({ type: "answer", gen: my, sdp: answer.sdp });
  }
}

const MESSAGES = {
  waiting: ["", "Περιμένει το κινητό… Σκάναρε το QR."],
  "page-open": ["", "Το κινητό άνοιξε τη σελίδα ✓ Πάτα «Έναρξη κάμερας» στο κινητό."],
  connecting: ["", "Σύνδεση με το κινητό…"],
  connected: ["ok", "Συνδέθηκε ✓ Η εικόνα του κινητού χρησιμοποιείται τώρα."],
  disconnected: ["bad", "Η σύνδεση διακόπηκε. Περίμενε λίγο ή πάτα «Έναρξη κάμερας» ξανά στο κινητό."],
  failed: ["bad", "Δεν έγινε σύνδεση. Έλεγξε ότι PC και κινητό είναι στο ίδιο Wi-Fi και ότι τα Windows επιτρέπουν το python στα Ιδιωτικά δίκτυα (δες README)."],
  closed: ["bad", "Το κινητό σταμάτησε την κάμερα."],
};

export function mountPhoneCamera(host, { onStream, label = "📱 Κινητό ως κάμερα" }) {
  if (!document.getElementById("pc-style")) {
    const st = document.createElement("style");
    st.id = "pc-style";
    st.textContent = STYLE;
    document.head.append(st);
  }
  const btn = Object.assign(document.createElement("button"), { className: "pc-btn", textContent: label });
  host.append(btn);

  let panel = null, stateBox = null;
  const showState = (kind, ua) => {
    const [cls, text] = MESSAGES[kind] || ["", kind];
    if (stateBox) { stateBox.className = "pc-state " + cls; stateBox.textContent = text; }
    if (kind === "connected") {
      btn.className = "pc-btn on";
      btn.textContent = "📱 Κινητό: συνδεδεμένο ✓";
      setTimeout(() => panel && closePanel(), 1200);
    } else if (kind === "disconnected" || kind === "failed" || kind === "closed") {
      btn.className = "pc-btn";
      btn.textContent = label;
    }
  };

  const phone = new PhoneCamera({
    onStream: (s) => { btn.className = "pc-btn on"; onStream(s); },
    onState: showState,
  });

  function closePanel() { panel?.remove(); panel = null; stateBox = null; }

  btn.onclick = async () => {
    if (panel) return;
    panel = document.createElement("div");
    panel.className = "pc-back";
    panel.onclick = (e) => { if (e.target === panel) closePanel(); };
    panel.innerHTML = `<div class="pc-card"><h3>📱 Κινητό ως κάμερα</h3>
      <ol><li>Βάλε το κινητό στο <b>ίδιο Wi-Fi</b> με τον υπολογιστή.</li>
      <li>Σκάναρε το QR με την κάμερα του κινητού και άνοιξε τον σύνδεσμο.</li>
      <li>Αν εμφανιστεί προειδοποίηση για το πιστοποιητικό, πάτα <b>Για προχωρημένους → Συνέχεια</b> (είναι ο δικός σου υπολογιστής).</li>
      <li>Πάτα <b>Έναρξη κάμερας</b> στο κινητό και στήριξέ το οριζόντια.</li></ol>
      <div id="pc-qrbox"></div><div class="pc-state" id="pc-state">Δημιουργία κωδικού…</div>
      <div class="pc-row"><button class="pc-btn" id="pc-close">Κλείσιμο</button></div></div>`;
    document.body.append(panel);
    panel.querySelector("#pc-close").onclick = closePanel;
    stateBox = panel.querySelector("#pc-state");
    try {
      const info = await phone.open();
      const box = panel.querySelector("#pc-qrbox");
      if (!box) return;
      const img = Object.assign(new Image(), { className: "pc-qr", alt: "QR", src: `/api/qr.svg?text=${encodeURIComponent(info.url)}` });
      const url = Object.assign(document.createElement("div"), { className: "pc-url", textContent: info.url });
      box.append(img, url);
      if (info.urls.length > 1) {
        const alt = Object.assign(document.createElement("div"), { className: "pc-url" });
        alt.textContent = "Αν δεν ανοίγει, δοκίμασε: " + info.urls.slice(1).join("  ·  ");
        box.append(alt);
      }
      if (stateBox) showState(phone.pc ? "connecting" : "waiting");
    } catch (e) {
      if (stateBox) { stateBox.className = "pc-state bad"; stateBox.textContent = `Δεν ξεκίνησε: ${e.message}`; }
    }
  };
  return phone;
}
