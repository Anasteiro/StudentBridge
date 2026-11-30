import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const { GESTURES, SMARTSCREEN_NOTE, renderGesturesTable, renderDesktopStatus } = require("../fp-desktop.js");

test("gestures table covers all 6 desktop gestures for both mouse and keys modes", () => {
  assert.equal(GESTURES.length, 6);
  const html = renderGesturesTable();
  assert.match(html, /Λειτουργία ποντικιού/);
  assert.match(html, /Λειτουργία πλήκτρων/);
  assert.match(html, /Στόμα δεξιά \/ αριστερά/);
  assert.match(html, /Και τα δύο μάτια 0,5 δευτ\./);
  assert.match(html, /διπλό κλικ/);
  assert.match(html, /Space/);
});

test("renderDesktopStatus routes the FacePilot download CTA to the central page", () => {
  const html = renderDesktopStatus({
    available: true,
    version: "0.1.0",
    file: "FacePilot-win64-0.1.0.zip",
    mb: 48.2,
    built: "2026-11-24",
    sha256: "a".repeat(64),
    unsigned: true,
    platform: "Windows 10/11, 64-bit",
  }, "/facepilot/download");
  assert.match(html, /href="\/facepilot\/download"/);
  assert.doesNotMatch(html, /\/api\/facepilot\/desktop\/download/);
  assert.match(html, /48\.2 MB/);
  assert.match(html, /έκδοση 0\.1\.0/);
  assert.match(html, new RegExp("a".repeat(64)));
  assert.match(html, /SmartScreen/);
  assert.match(html, /Εκτέλεση οπωσδήποτε/);
  assert.ok(SMARTSCREEN_NOTE.includes("SmartScreen"));
});

test("unavailable build state still links to the FacePilot download page", () => {
  const html = renderDesktopStatus({ available: false, how: "facepilot\\desktop\\build.bat" }, "/facepilot/download");
  assert.match(html, /href="\/facepilot\/download"/);
  assert.match(html, /facepilot\\desktop\\build\.bat/);
  assert.match(html, /Νέος έλεγχος/);
});

test("settings.html links to the FacePilot download page and retains privacy and stop instructions", () => {
  const html = fs.readFileSync(path.join(WEB, "settings.html"), "utf8");
  assert.match(html, /id="fp-desktop"/);
  assert.match(html, /Ξεκίνα με το FacePilot/);
  assert.match(html, /σελίδα λήψεων FacePilot/);
  assert.match(html, /οι σύνδεσμοι είναι προσωρινοί/);
  assert.match(html, /F9/);
  assert.match(html, /γωνία της οθόνης/);
  assert.match(html, /fp-desktop\.js/);
  const onb = fs.readFileSync(path.join(WEB, "sb-onboarding.js"), "utf8");
  assert.match(onb, /SB\.routes\.facepilotDownload/);
  assert.doesNotMatch(onb, /href="\/settings#fp-desktop"/);
});
