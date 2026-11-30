// The floating panel shown on the lecture page. Receives results from the recorder.
const params = new URLSearchParams(location.search);
const TAB = Number(params.get("tab"));
const SERVER = params.get("server") || "http://localhost:8000";
const $ = (id) => document.getElementById(id);
if (params.get("buddy")) document.body.classList.add("buddy");

const player = new SignPlayer($("stage"), $("nowWord"), SERVER);
let lastSeq = 0;

chrome.storage.local.get("character").then(({ character }) => {
  const c = character || "/avatars/default.vrm";
  if (c !== "none") player.enableAvatar(c).catch((e) => ($("status").textContent = `⚠ χαρακτήρας: ${e.message}`));
});
let total = 0, signed = 0;

chrome.runtime.onMessage.addListener((msg) => {
  if (msg.target !== "panel" || msg.tabId !== TAB) return;
  if (msg.type === "status") $("status").textContent = msg.text;
  if (msg.type === "error") $("status").textContent = `⚠ ${msg.error}`;
  if (msg.type === "partial" && msg.text) {
    // words two hypotheses agree on stay plain; the still-changing tail is greyed (signs wait for the final)
    const stable = msg.stable && msg.text.startsWith(msg.stable) ? msg.stable : "";
    const tail = Object.assign(document.createElement("span"), { textContent: msg.text.slice(stable.length) + " …" });
    tail.style.opacity = "0.55";
    $("caption").replaceChildren(stable, tail);
  }
  if (msg.type === "result") {
    $("status").textContent = "● Ζωντανά";
    for (const s of msg.data.segments) {
      $("caption").textContent = s.text;
      player.push(s.tokens);
      total += s.tokens.length;
      signed += s.tokens.filter((t) => t.type === "sign").length;
    }
    if (total) $("coverage").textContent = `${Math.round((100 * signed) / total)}%`;
  }
});
