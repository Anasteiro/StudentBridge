#!/usr/bin/env node
/**
 * Local accessibility runner (tool, not a CI test): launches headless Chrome over CDP,
 * visits every StudentBridge screen across all 4 themes (light, cream, dark, contrast),
 * injects vendored axe-core (/static/vendor/axe-core/axe.min.js), and reports WCAG 2.1 A/AA violations.
 *
 * Usage:
 *   node platform/web/tests/axe_run.mjs [baseUrl] [lessonId]
 *   e.g. node platform/web/tests/axe_run.mjs http://127.0.0.1:8101 3d5f616fa174
 */
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";

const BASE = (process.argv[2] || "http://127.0.0.1:8100").replace(/\/$/, "");
const LESSON = process.argv[3] || "";
const PORT = Number(process.env.AXE_CDP_PORT || 9235);
const THEMES = ["light", "cream", "dark", "contrast"];

const CHROME_CANDIDATES = [
  process.env.CHROME_PATH,
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
].filter(Boolean);

const CHROME = CHROME_CANDIDATES.find(p => fs.existsSync(p));
if (!CHROME) {
  console.error("Chrome not found. Set CHROME_PATH.");
  process.exit(2);
}

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function setProfile(patch) {
  const r = await fetch(`${BASE}/api/profile`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(patch),
  });
  if (!r.ok) throw new Error(`PUT /api/profile -> HTTP ${r.status}`);
  return r.json();
}

async function waitForChrome() {
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      if (r.ok) {
        const list = await r.json();
        const target = list.find(t => t.type === "page");
        if (target) return target.webSocketDebuggerUrl;
      }
    } catch {}
    await sleep(200);
  }
  throw new Error("Headless Chrome CDP did not respond");
}

class CDP {
  constructor(url) {
    this.ws = new WebSocket(url);
    this.id = 0;
    this.pending = new Map();
    this.ready = new Promise((res, rej) => {
      this.ws.addEventListener("open", res);
      this.ws.addEventListener("error", rej);
    });
    this.ws.addEventListener("message", ev => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { res, rej } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        msg.error ? rej(new Error(msg.error.message)) : res(msg.result);
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((res, rej) => {
      this.pending.set(id, { res, rej });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  close() { this.ws.close(); }
}

async function main() {
  const lessons = await fetch(`${BASE}/api/lessons`).then(r => r.json()).catch(() => []);
  const lessonId = LESSON || (lessons[0] && lessons[0].id) || "";
  const privCheck = await fetch(`${BASE}/privacy`).then(r => r.ok).catch(() => false);
  const howCheck = await fetch(`${BASE}/how`).then(r => r.ok).catch(() => false);
  const pages = [
    ["home", "/"],
    ["library", "/library"],
    ["clearnotes", "/clearnotes"],
    ["settings", "/settings"],
    ["insights", "/insights"],
    ["privacy", privCheck ? "/privacy" : "/static/privacy.html"],
    ["how", howCheck ? "/how" : "/static/how.html"],
    ["facepilot", "/facepilot/download"],
  ];
  if (lessonId) pages.push(["workspace", `/workspace/${lessonId}`]);

  const origProfile = await fetch(`${BASE}/api/profile`).then(r => r.json());
  const userDir = fs.mkdtempSync(path.join(os.tmpdir(), "sb-axe-"));
  const chrome = spawn(CHROME, [
    "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
    `--remote-debugging-port=${PORT}`, `--user-data-dir=${userDir}`, "about:blank",
  ], { stdio: "ignore" });

  let totalViolations = 0;
  try {
    const cdp = new CDP(await waitForChrome());
    await cdp.ready;
    await cdp.send("Page.enable");
    await cdp.send("Runtime.enable");
    await cdp.send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });

    await setProfile({ theme: "light", font_scale: 1.0, onboarded: true, sign: { enabled: true } });

    for (const [name, urlPath] of pages) {
      await cdp.send("Page.navigate", { url: `${BASE}${urlPath}` });
      await sleep(name === "workspace" ? 2000 : 900);
      if (name === "workspace") {
        // wait briefly if notes finish fast, otherwise audit current state
        const t0 = Date.now();
        while (Date.now() - t0 < 22000) {
          const ev = await cdp.send("Runtime.evaluate", {
            expression: `Boolean(document.querySelector('#notes')?.children.length || document.querySelector('#err-box:not([hidden])'))`,
            returnByValue: true,
          });
          if (ev.result?.value) break;
          await sleep(400);
        }
      }
      for (const theme of THEMES) {
        await cdp.send("Runtime.evaluate", { expression: `document.documentElement.setAttribute('data-theme', '${theme}')` });
        await sleep(150);
        const expr = `(async () => {
          if (!window.axe || typeof window.axe.run !== 'function') {
            await new Promise((res, rej) => {
              const s = document.createElement('script');
              s.src = '/static/vendor/axe-core/axe.min.js';
              s.onload = res; s.onerror = rej;
              document.head.appendChild(s);
            });
          }
          const res = await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] } });
          return JSON.stringify(res.violations.map(v => ({
            id: v.id, impact: v.impact, help: v.help,
            nodes: v.nodes.slice(0, 3).map(n => ({ target: n.target.join(' '), summary: n.failureSummary }))
          })));
        })()`;
        const ev = await cdp.send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
        const violations = JSON.parse(ev.result.value);
        totalViolations += violations.length;
        const mark = violations.length === 0 ? "OK" : `FAIL (${violations.length})`;
        console.log(`[${mark}] ${name} (${theme})`);
        for (const v of violations) {
          console.log(`  - [${v.impact}] ${v.id}: ${v.help}`);
          for (const n of v.nodes) console.log(`      ${n.target}`);
        }
      }
    }
    // Also audit the first-run onboarding dialog open on / across all 4 themes
    await setProfile({ theme: "light", font_scale: 1.0, onboarded: false, sign: { enabled: false } });
    await cdp.send("Page.navigate", { url: `${BASE}/` });
    await sleep(1000);
    for (const theme of THEMES) {
      await cdp.send("Runtime.evaluate", { expression: `document.documentElement.setAttribute('data-theme', '${theme}')` });
      await sleep(150);
      const expr = `(async () => {
        if (!window.axe || typeof window.axe.run !== 'function') {
          await new Promise((res, rej) => {
            const s = document.createElement('script');
            s.src = '/static/vendor/axe-core/axe.min.js';
            s.onload = res; s.onerror = rej;
            document.head.appendChild(s);
          });
        }
        const res = await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] } });
        return JSON.stringify(res.violations.map(v => ({
          id: v.id, impact: v.impact, help: v.help,
          nodes: v.nodes.slice(0, 3).map(n => ({ target: n.target.join(' '), summary: n.failureSummary }))
        })));
      })()`;
      const ev = await cdp.send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
      const violations = JSON.parse(ev.result.value);
      totalViolations += violations.length;
      const mark = violations.length === 0 ? "OK" : `FAIL (${violations.length})`;
      console.log(`[${mark}] onboarding (${theme})`);
      for (const v of violations) {
        console.log(`  - [${v.impact}] ${v.id}: ${v.help}`);
        for (const n of v.nodes) console.log(`      ${n.target}`);
      }
    }

    cdp.close();
  } finally {
    await setProfile(origProfile).catch(() => {});
    chrome.kill();
    try { fs.rmSync(userDir, { recursive: true, force: true }); } catch {}
  }
  console.log(`\nTotal WCAG 2.1 A/AA violations: ${totalViolations}`);
  process.exit(totalViolations > 0 ? 1 : 0);
}

main().catch(e => { console.error(e); process.exit(2); });
