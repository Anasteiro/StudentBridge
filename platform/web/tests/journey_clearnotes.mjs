#!/usr/bin/env node
/* ClearNotes user journey in real headless Chrome (a tool, not a CI test: needs Chrome and a running server).
     node platform/web/tests/journey_clearnotes.mjs http://127.0.0.1:8101
   Paste text → adapted page → hide/show «Τι άλλαξε» → full screen → Esc → read aloud with a fake on-device Greek
   voice (headless Chrome has none) → pause / resume / skip → stop when the notes are closed. Exit code 1 on failure. */
import { launch, sleep } from "./cdp.mjs";

const BASE = (process.argv[2] || "http://127.0.0.1:8100").replace(/\/$/, "");
const results = [];
const check = (name, ok, extra = "") => { results.push([ok ? "PASS" : "FAIL", name, extra]); };

const FAKE_SPEECH = `(() => {
  const said = []; let cur = null;
  window.__said = said; window.__cancels = 0;
  class U { constructor(t) { this.text = t; } }
  const voices = [{name: "Fake Greek (local)", lang: "el-GR", localService: true, voiceURI: "fake-el"},
                  {name: "Google ελληνικά", lang: "el-GR", localService: false, voiceURI: "online-el"}];
  const synth = { speaking: false, getVoices: () => voices, addEventListener() {},
    speak(u) { said.push([u.text, u.rate, u.voice && u.voice.voiceURI]); cur = u; this.speaking = true; },
    cancel() { window.__cancels++; const u = cur; cur = null; this.speaking = false; if (u && u.onerror) u.onerror({error: "interrupted"}); },
    pause() {}, resume() {} };
  window.__finish = () => { const u = cur; cur = null; if (u && u.onend) u.onend({}); };
  Object.defineProperty(window, "speechSynthesis", {value: synth, configurable: true});
  window.SpeechSynthesisUtterance = U;
})();`;

const b = await launch({ port: 9241 });
try {
  await fetch(BASE + "/api/profile", { method: "PUT", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ onboarded: true, facepilot: { enabled: false } }) });
  await b.goto(BASE + "/clearnotes");
  await b.waitFor(`document.querySelector('input[name=profile]')`);
  await b.evaluate(`document.getElementById('tab-text').click();
    document.getElementById('text').value = '# Γράφοι\\n\\nΈνας γράφος έχει κορυφές και ακμές. Κάθε ακμή συνδέει δύο κορυφές.\\n\\n# Δέντρα\\n\\nΈνα δέντρο δεν έχει κύκλους. Έχει n-1 ακμές.';
    document.getElementById('go').click(); true`);
  await b.waitFor(`!document.getElementById('result').hidden`, 30000);
  check("adapted result shown", true);
  await b.waitFor(`(() => { try { return !!document.getElementById('frame').contentWindow.UBReader } catch (e) { return false } })()`);
  check("reader loaded inside the frame", true);

  // «Τι άλλαξε» panel
  const before = await b.evaluate(`({hidden: document.getElementById('cn-report').hidden, exp: document.getElementById('toggle-report').getAttribute('aria-expanded'), w: document.getElementById('frame').offsetWidth})`);
  await b.evaluate(`document.getElementById('toggle-report').click(); true`);
  const after = await b.evaluate(`({hidden: document.getElementById('cn-report').hidden, exp: document.getElementById('toggle-report').getAttribute('aria-expanded'), w: document.getElementById('frame').offsetWidth, label: document.getElementById('toggle-report').textContent})`);
  check("panel hides, aria-expanded=false, notes get wider", !before.hidden && after.hidden && after.exp === "false" && after.w > before.w, JSON.stringify({ before, after }));
  await b.goto(BASE + "/clearnotes");
  check("hidden panel choice is remembered", await b.evaluate(`JSON.parse(localStorage.getItem('sb.cn.view')).report === false`));
  await b.evaluate(`localStorage.removeItem('sb.cn.view'); true`);
  await b.goto(BASE + "/clearnotes");
  await b.waitFor(`document.querySelector('input[name=profile]')`);
  await b.evaluate(`document.getElementById('tab-text').click(); document.getElementById('text').value = '# Α\\n\\nΚείμενο εδώ. Και άλλο.\\n\\n# Β\\n\\nΔεύτερη ενότητα.'; document.getElementById('go').click(); true`);
  await b.waitFor(`!document.getElementById('result').hidden`, 30000);

  // immersive
  await b.evaluate(`document.getElementById('immersive').focus(); document.getElementById('immersive').click(); true`);
  await sleep(300);
  const imm = await b.evaluate(`({cls: document.body.classList.contains('cn-immersive'), top: getComputedStyle(document.querySelector('.top')).display,
    bar: !document.getElementById('immersive-bar').hidden, report: document.getElementById('cn-report').hidden,
    frameH: document.getElementById('frame').getBoundingClientRect().height, vh: innerHeight,
    exitVisible: document.getElementById('immersive-exit').offsetParent !== null})`);
  check("immersive: navigation hidden, exit visible, panel hidden, notes fill the screen",
    imm.cls && imm.top === "none" && imm.bar && imm.report && imm.exitVisible && imm.frameH > imm.vh * 0.8, JSON.stringify(imm));
  await b.evaluate(`document.getElementById('immersive-report').click(); true`);
  check("panel can be opened inside immersive", await b.evaluate(`!document.getElementById('cn-report').hidden`));
  await b.evaluate(`document.body.focus(); true`);
  await b.key("Escape", "Escape", { vk: 27 });
  await sleep(200);
  const out = await b.evaluate(`({cls: document.body.classList.contains('cn-immersive'), focus: document.activeElement && document.activeElement.id, top: getComputedStyle(document.querySelector('.top')).display, report: document.getElementById('cn-report').hidden})`);
  check("Esc leaves immersive and focus returns to the button", !out.cls && out.focus === "immersive" && out.top !== "none" && !out.report, JSON.stringify(out));

  // Esc from inside the notes frame
  await b.evaluate(`document.getElementById('immersive').click(); true`);
  await sleep(150);
  await b.evaluate(`(() => { const w = document.getElementById('frame').contentWindow; w.dispatchEvent(new w.KeyboardEvent('keydown', {key: 'Escape', bubbles: true})); return true })()`);
  check("Esc pressed inside the notes also leaves immersive", await b.evaluate(`!document.body.classList.contains('cn-immersive')`));

  // read aloud, in the adapted page itself, with a fake on-device Greek voice
  const view = await b.evaluate(`document.getElementById('frame').getAttribute('src')`);
  await b.send("Page.addScriptToEvaluateOnNewDocument", { source: FAKE_SPEECH });
  await b.goto(BASE + view);
  await sleep(700);
  const ui = await b.evaluate(`({voice: document.querySelector('[data-tts=voice]').value, opts: [...document.querySelectorAll('[data-tts=voice] option')].map(o => o.textContent),
    msg: document.querySelector('.tts-msg').textContent, inDrawer: !!document.querySelector('details.tools [data-tts=play]')})`);
  check("voice list: on-device Greek voice chosen, online voice not offered, bar outside the drawer",
    ui.voice === "fake-el" && !ui.opts.some((o) => /Google/.test(o)) && !ui.inDrawer, JSON.stringify(ui));
  await b.evaluate(`document.querySelector('[data-tts=play]').click(); true`);
  let st = await b.evaluate(`({said: __said.slice(), speaking: document.querySelectorAll('.speaking').length, pos: document.querySelector('[data-tts=pos]').textContent, play: document.querySelector('[data-tts=play]').textContent})`);
  check("play: first piece spoken in Greek voice, highlighted, progress shown", st.said.length === 1 && st.said[0][2] === "fake-el" && st.speaking === 1 && /Πρόταση 1 από/.test(st.pos) && st.play === "Παύση", JSON.stringify(st));
  await b.evaluate(`__finish(); true`);
  st = await b.evaluate(`({said: __said.length, pos: document.querySelector('[data-tts=pos]').textContent})`);
  check("advances to the next sentence", st.said === 2 && /Πρόταση 2/.test(st.pos), JSON.stringify(st));
  await b.evaluate(`document.querySelector('[data-tts=play]').click(); true`);
  st = await b.evaluate(`({state: UBReader.state, play: document.querySelector('[data-tts=play]').textContent, said: __said.length})`);
  check("pause", st.state === "paused" && st.play === "Συνέχεια" && st.said === 2, JSON.stringify(st));
  await b.evaluate(`document.querySelector('[data-tts=play]').click(); true`);
  st = await b.evaluate(`({state: UBReader.state, last: __said.at(-1)[0], prev: __said.at(-2)[0]})`);
  check("resume repeats the interrupted sentence", st.state === "playing" && st.last === st.prev, JSON.stringify(st));
  await b.evaluate(`document.querySelector('[data-tts=next-sec]').click(); true`);
  st = await b.evaluate(`({last: __said.at(-1)[0], hl: document.querySelector('.speaking') && document.querySelector('.speaking').closest('.sec').id})`);
  check("next section jumps to the next heading", st.hl === "s1", JSON.stringify(st));
  await b.evaluate(`const r = document.querySelector('[data-tts=rate]'); r.value = 1.5; r.dispatchEvent(new Event('input')); document.querySelector('[data-tts=next]').click(); true`);
  st = await b.evaluate(`({rate: __said.at(-1)[1], out: document.querySelector('[data-tts=rate-out]').textContent})`);
  check("speed change applies to the next piece", st.rate === 1.5 && st.out === "1,5×", JSON.stringify(st));
  await b.evaluate(`document.querySelector('[data-tts=stop]').click(); true`);
  st = await b.evaluate(`({state: UBReader.state, hl: document.querySelectorAll('.speaking').length, stopDisabled: document.querySelector('[data-tts=stop]').disabled})`);
  check("stop clears highlight and disables controls", st.state === "idle" && st.hl === 0 && st.stopDisabled, JSON.stringify(st));
  check("no script errors", b.logs.length === 0, b.logs.join(" | "));
} catch (e) {
  check("journey ran to the end", false, e.message);
} finally {
  await b.close();
}
for (const r of results) console.log(r[0], "·", r[1], r[0] === "FAIL" ? "· " + r[2] : "");
const failed = results.filter((r) => r[0] === "FAIL").length;
console.log(`\n${results.length - failed}/${results.length} checks passed`);
process.exit(failed ? 1 : 0);
