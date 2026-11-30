#!/usr/bin/env node
/* axe-core on interactive states the page-load sweep (axe_run.mjs) never reaches (a tool: needs Chrome + server):
     node platform/web/tests/axe_states.mjs http://127.0.0.1:8100
   ClearNotes result · ClearNotes full screen · the adapted notes page itself · Settings › SignFlow open.
   WCAG 2.0/2.1/2.2 A+AA rules, light and contrast themes. Exit code 1 on any violation. */
import { launch, sleep } from "./cdp.mjs";

const BASE = (process.argv[2] || "http://127.0.0.1:8100").replace(/\/$/, "");
const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
let total = 0;

async function axe(b, label, frame = false) {
  const target = frame ? "document.getElementById('frame').contentWindow" : "window";
  const res = await b.evaluate(`(async () => {
    const w = ${target};
    if (!w.axe) await new Promise((ok, bad) => { const s = w.document.createElement('script'); s.src = '/static/vendor/axe-core/axe.min.js'; s.onload = ok; s.onerror = bad; w.document.head.appendChild(s); });
    const r = await w.axe.run(w.document, {runOnly: {type: 'tag', values: ${JSON.stringify(TAGS)}}});
    return r.violations.map(v => v.id + ' (' + v.impact + '): ' + v.nodes.slice(0, 3).map(n => n.target.join(' ')).join(' | '));
  })()`);
  total += res.length;
  console.log(res.length ? `[FAIL] ${label}\n  - ${res.join("\n  - ")}` : `[OK] ${label}`);
}

const b = await launch({ port: 9245 });
try {
  for (const theme of ["light", "contrast"]) {
    await fetch(BASE + "/api/profile", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ theme, onboarded: true }) });
    await b.goto(BASE + "/clearnotes");
    await b.waitFor(`document.querySelector('input[name=profile]')`);
    await b.evaluate(`document.getElementById('tab-text').click(); document.getElementById('text').value = '# Γράφοι\\n\\nΈνας γράφος έχει κορυφές και ακμές. Κάθε ακμή συνδέει δύο κορυφές.\\n\\n# Δέντρα\\n\\nΈνα δέντρο δεν έχει κύκλους.'; document.getElementById('go').click(); true`);
    await b.waitFor(`!document.getElementById('result').hidden`, 30000);
    await sleep(800);
    await axe(b, `clearnotes result (${theme})`);
    await axe(b, `adapted notes page in the frame (${theme})`, true);
    await b.evaluate(`document.getElementById('immersive').click(); true`); await sleep(400);
    await axe(b, `clearnotes full screen (${theme})`);
    await b.evaluate(`document.getElementById('immersive-exit').click(); document.getElementById('toggle-report').click(); true`);
    await axe(b, `clearnotes panel hidden (${theme})`);
    await b.evaluate(`document.getElementById('toggle-report').click(); true`);
    await b.goto(BASE + "/settings#sign-h");
    await b.waitFor(`document.getElementById('sg-sign').open`);
    await sleep(2000);   // let the group open and the character list load before measuring
    await axe(b, `settings › SignFlow open (${theme})`);
  }
} finally {
  await fetch(BASE + "/api/profile", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ theme: "auto" }) });
  await b.close();
}
console.log(`\nTotal WCAG 2.2 A/AA violations in interactive states: ${total}`);
process.exit(total ? 1 : 0);
