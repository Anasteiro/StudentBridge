// Evaluate an expression in the SignBridge embed page while a sign plays: node probe.mjs "word" "expr" [times] [every]
import { spawn } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
const [text, expr, times = "8", every = "150"] = process.argv.slice(2);
const exe = ["C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Google/Chrome/Application/chrome.exe"].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), "sbprobe-")), PORT = 9341;
const br = spawn(exe, ["--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, "--use-angle=swiftshader", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let targets; for (let i = 0; i < 50 && !targets; i++) { try { targets = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json(); } catch { await sleep(200); } }
const ws = new WebSocket(targets.find((t) => t.type === "page").webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const wait = new Map(); ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); } });
const send = (method, params = {}) => new Promise((r) => { const i = ++id; wait.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (e) => { const r = await send("Runtime.evaluate", { expression: e, returnByValue: true }); return r.result.result.value ?? r.result.exceptionDetails?.text; };
await send("Page.navigate", { url: `http://127.0.0.1:8000/embed?play=${encodeURIComponent(text)}` });
for (let i = 0; i < 80; i++) { if (await ev("(document.getElementById('now')||{}).textContent||''")) break; await sleep(150); }
// headless Chrome runs requestAnimationFrame only for frames it is asked to draw: a screenshot per sample drives it
for (let k = 0; k < +times; k++) { const t0 = Date.now(); while (Date.now() - t0 < +every) await send("Page.captureScreenshot", { format: "jpeg", quality: 10 }); console.log(JSON.stringify(await ev(expr))); }
ws.close(); br.kill();
