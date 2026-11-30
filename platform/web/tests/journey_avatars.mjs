#!/usr/bin/env node
/* SignFlow character journey in real headless Chrome (a tool, not a CI test: needs Chrome, the platform on :8100,
   SignFlow on :8000 and a VRM file you are allowed to use):
     node platform/web/tests/journey_avatars.mjs http://127.0.0.1:8100 path/to/character.vrm
   Settings › SignFlow → bad file refused → upload VRM → preview loads it in the SignFlow player → select it (profile)
   → delete it → selection falls back to the default. Exit code 1 on failure. */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { launch, sleep } from "./cdp.mjs";

const BASE = (process.argv[2] || "http://127.0.0.1:8100").replace(/\/$/, "");
const VRM = path.resolve(process.argv[3] || "");
if (!fs.existsSync(VRM)) { console.error("usage: journey_avatars.mjs <base> <file.vrm>"); process.exit(2); }
const results = [];
const check = (name, ok, extra = "") => { results.push([ok ? "PASS" : "FAIL", name, extra]); console.log(ok ? "PASS" : "FAIL", name, ok ? "" : extra); };

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "sb-av-"));
const bad = path.join(tmp, "not-a-character.vrm");
fs.writeFileSync(bad, "MZ this is not a model");

const b = await launch({ port: 9243, height: 1100 });
async function setFile(file) {
  const doc = await b.send("DOM.getDocument", { depth: -1 });
  const { nodeId } = await b.send("DOM.querySelector", { nodeId: doc.root.nodeId, selector: "#avatar-file" });
  await b.send("DOM.setFileInputFiles", { nodeId, files: [file] });
}
try {
  await fetch(BASE + "/api/profile", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ onboarded: true, sign: { avatar: "" } }) });
  await b.goto(BASE + "/settings#sign-h");
  await b.waitFor(`document.getElementById('sg-sign').open && document.getElementById('avatar-tools') && !document.getElementById('avatar-tools').hidden`);
  const before = await b.evaluate(`document.querySelectorAll('#avatar-list input[name=sign_avatar]').length`);
  check("character list loads from SignFlow (with the no-character option)", before >= 1, String(before));

  await setFile(bad);
  await b.waitFor(`/Δεν προστέθηκε/.test(document.getElementById('avatar-msg').textContent)`);
  check("a broken file is refused with a reason", true, await b.evaluate(`document.getElementById('avatar-msg').textContent`));

  await setFile(VRM);
  await b.waitFor(`/Προστέθηκε/.test(document.getElementById('avatar-msg').textContent) || /Δεν προστέθηκε/.test(document.getElementById('avatar-msg').textContent)`, 60000);
  const added = await b.evaluate(`({msg: document.getElementById('avatar-msg').textContent, n: document.querySelectorAll('#avatar-list input[name=sign_avatar]').length, custom: document.querySelectorAll('[data-av-act=remove]').length})`);
  check("upload: the character is checked, stored and listed", /Προστέθηκε/.test(added.msg) && added.n === before + 1 && added.custom >= 1, JSON.stringify(added));

  await b.waitFor(`/ο χαρακτήρας φόρτωσε|δεν φόρτωσε/.test(document.getElementById('avatar-pmsg').textContent)`, 60000);
  const prev = await b.evaluate(`document.getElementById('avatar-pmsg').textContent`);
  check("preview: the uploaded character loads in the SignFlow player", /ο χαρακτήρας φόρτωσε/.test(prev), prev);
  await sleep(1500);
  await b.screenshot(path.join(tmp, "avatar_preview.png"));

  const url = await b.evaluate(`(() => { const r = [...document.querySelectorAll('#avatar-list input[name=sign_avatar]')].find(i => i.value.startsWith('/avatars/user/')); r.click(); return r.value })()`);
  await sleep(600);
  const prof = await (await fetch(BASE + "/api/profile")).json();
  check("selecting it saves it in the shared profile", prof.sign.avatar === url, prof.sign.avatar + " vs " + url);

  await b.evaluate(`window.confirm = () => true; document.querySelector('[data-av-act=remove]').click(); true`);
  await b.waitFor(`/Διαγράφηκε/.test(document.getElementById('avatar-msg').textContent)`, 20000);
  const prof2 = await (await fetch(BASE + "/api/profile")).json();
  const after = await b.evaluate(`({n: document.querySelectorAll('#avatar-list input[name=sign_avatar]').length, checked: (document.querySelector('#avatar-list input:checked') || {}).value})`);
  check("delete: removed, and the selection falls back to the default", after.n === before && prof2.sign.avatar === "", JSON.stringify({ after, saved: prof2.sign.avatar }));
  check("no script errors", b.logs.length === 0, b.logs.join(" | "));
  console.log("screenshot:", path.join(tmp, "avatar_preview.png"));
} catch (e) {
  check("journey ran to the end", false, e.message);
} finally {
  await b.close();
}
for (const r of results) console.log(r[0], "·", r[1], r[0] === "FAIL" ? "· " + r[2] : "");
const failed = results.filter((r) => r[0] === "FAIL").length;
console.log(`\n${results.length - failed}/${results.length} checks passed`);
process.exit(failed ? 1 : 0);
