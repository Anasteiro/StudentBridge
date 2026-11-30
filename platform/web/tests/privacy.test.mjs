import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

test("privacy.html includes Greek default and English toggle panels with all required claims and no emoji", () => {
  const html = fs.readFileSync(path.join(WEB, "privacy.html"), "utf8");
  assert.match(html, /<html lang="el">/);
  assert.match(html, /id="priv-el"[^>]*role="tabpanel"/);
  assert.match(html, /id="priv-en"[^>]*lang="en"[^>]*hidden/);
  // Key Greek "never" & "internet" bullets from docs/PRIVACY.md
  assert.match(html, /Δεν ζητάμε, δεν αποθηκεύουμε και δεν βλέπουμε τον κωδικό σου/);
  assert.match(html, /Δεν παρακάμπτουμε το «απαγόρευση λήψης»/);
  assert.match(html, /τουλάχιστον 5 φοιτητές/);
  assert.match(html, /uniflix\.uoa\.gr/);
  assert.match(html, /\*\.uoa\.gr/);
  assert.match(html, /«κάμερα ενεργή»/);
  assert.match(html, /127\.0\.0\.1/);
  // Key English bullets
  assert.match(html, /We never ask for, store or see your eClass password/);
  assert.match(html, /groups of at least 5 students/);
  assert.match(html, /Settings › "Erase all my data"/);
  // No emoji
  assert.doesNotMatch(html, /[\u{1F300}-\u{1FAFF}]/u);
});

test("privacy page is linked from shell footer, settings, home footer, and onboarding", () => {
  for (const fname of ["sb-shell.js", "settings.html", "home.html", "sb-onboarding.js"]) {
    const src = fs.readFileSync(path.join(WEB, fname), "utf8");
    assert.match(src, /href="\/privacy"/, `${fname} should link to /privacy`);
  }
});
