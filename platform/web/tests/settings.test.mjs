import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

test("Settings is grouped into 4 collapsible sections with only Reading & Appearance open by default", () => {
  const html = fs.readFileSync(path.join(WEB, "settings.html"), "utf8");
  const groups = [...html.matchAll(/<details class="set-group card" id="([^"]+)"(\s+open)?>/g)];
  assert.deepEqual(groups.map(m => [m[1], !!m[2]]), [
    ["sg-read", true],
    ["sg-sign", false],
    ["sg-fp", false],
    ["sg-data", false],
  ]);
  for (const label of ["Ανάγνωση &amp; εμφάνιση", "Νοηματική", "FacePilot", "Τα δεδομένα μου"]) {
    assert.ok(html.includes(label), `expected group "${label}" in settings.html`);
  }
  // Nothing removed: all deep-link anchors remain intact
  for (const id of ["look-h", "read-h", "needs-h", "sign-h", "fp-h", "fp-desktop", "conn-h", "cnq-h", "reset-h", "erase-h"]) {
    assert.ok(html.includes(`id="${id}"`), `expected anchor #${id} preserved in settings.html`);
  }
});
