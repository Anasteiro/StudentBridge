// Render a word or sentence on the avatar in a real (headless) browser and save a screenshot every N ms, so a sign
// can be LOOKED AT before and after a change (owner: "it should not look possessed").
//   node tools/render_sign.mjs "μπορώ" out_dir [--every 150] [--count 24] [--port 9333] [--size W,H] [--wall] [--probe "js expr"]
// Frames are EXACTLY --every ms of the page's own clock apart: the browser runs on virtual time, advanced one step per
// frame, so a slow software renderer cannot skip parts of a sign (it did: a 1 s sign used to fit into 2 of 30 shots
// taken "every 45 ms"). --wall: the old behaviour, screenshots on the wall clock.
// Needs SignBridge on 127.0.0.1:8000 and Microsoft Edge or Chrome. Talks to the browser over CDP on 127.0.0.1 only.
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const [text, outDir = "render_out", ...rest] = process.argv.slice(2);
const opt = (k, d) => { const i = rest.indexOf(k); return i >= 0 ? Number(rest[i + 1]) : d; };
const EVERY = opt("--every", 150), COUNT = opt("--count", 24), PORT = opt("--port", 9333);
const sizeArg = rest.indexOf("--size") >= 0 ? rest[rest.indexOf("--size") + 1] : "420,560";   // e.g. --size 900,1000
const avatarArg = rest.indexOf("--avatar") >= 0 ? rest[rest.indexOf("--avatar") + 1] : "";
if (!text) { console.error('usage: node tools/render_sign.mjs "text" out_dir'); process.exit(2); }
const BROWSERS = ["C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe", "/usr/bin/google-chrome", "/usr/bin/chromium",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"];
const exe = BROWSERS.find((p) => fs.existsSync(p));
if (!exe) { console.error("No Edge/Chrome found"); process.exit(2); }
fs.mkdirSync(outDir, { recursive: true });
const prof = fs.mkdtempSync(path.join(os.tmpdir(), "sbrender-"));
const br = spawn(exe, ["--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, `--window-size=${sizeArg}`,
  "--use-angle=swiftshader", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let ws;
try {
  let targets;
  for (let i = 0; i < 50 && !targets; i++) {
    try { targets = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json(); } catch { await sleep(200); }
  }
  const page = targets.find((t) => t.type === "page");
  ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener("open", r));
  let id = 0; const wait = new Map(); let budgetDone = null;
  ws.addEventListener("message", (e) => {
    const m = JSON.parse(e.data);
    if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); }
    if (m.method === "Emulation.virtualTimeBudgetExpired" && budgetDone) { budgetDone(); budgetDone = null; }
  });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; wait.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await send("Page.enable");
  const [vw, vh] = sizeArg.split(",").map(Number);                // a fixed viewport: headless Chrome shrank it mid-run
  await send("Emulation.setDeviceMetricsOverride", { width: vw, height: vh, deviceScaleFactor: 1, mobile: false });
  const avQ = avatarArg ? `&avatar=${encodeURIComponent(avatarArg)}` : "";
  await send("Page.navigate", { url: `http://127.0.0.1:8000/embed?play=${encodeURIComponent(text)}${avQ}` });
  // wait until a sign is actually playing (the word card appears), then capture
  for (let i = 0; i < 80; i++) {
    const r = await send("Runtime.evaluate", { expression: "(document.getElementById('now')||{}).textContent||''", returnByValue: true });
    if (r.result && r.result.result && r.result.result.value) break;
    await sleep(150);
  }
  const wall = rest.includes("--wall");
  const probe = rest.indexOf("--probe") >= 0 ? rest[rest.indexOf("--probe") + 1] : "";
  if (!wall) await send("Emulation.setVirtualTimePolicy", { policy: "pause" });
  for (let k = 0; k < COUNT; k++) {
    const t0 = Date.now();
    const s = await send("Page.captureScreenshot", { format: "png" });
    fs.writeFileSync(path.join(outDir, `f${String(k).padStart(2, "0")}.png`), Buffer.from(s.result.data, "base64"));
    if (probe) {                                                    // --probe "js expression": logged at every frame
      const r = await send("Runtime.evaluate", { expression: `JSON.stringify(${probe})`, returnByValue: true });
      console.log(`f${String(k).padStart(2, "0")}`, r.result?.result?.value ?? r.result?.exceptionDetails?.text);
    }
    if (wall) { await sleep(Math.max(0, EVERY - (Date.now() - t0))); continue; }
    const done = new Promise((r) => { budgetDone = r; });
    await send("Emulation.setVirtualTimePolicy", { policy: "advance", budget: EVERY });
    await done;                                                     // the page's clock moved exactly EVERY ms
  }
  console.log(`saved ${COUNT} frames every ${EVERY} ms in ${outDir}`);
} finally {
  try { ws && ws.close(); } catch {}
  br.kill();
}
