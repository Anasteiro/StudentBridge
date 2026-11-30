import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const { checkLocalFile, selectedValue, renderList } = require("../sign-avatars.js");

const LIST = [
  { id: "default", name: "default", url: "/avatars/default.vrm", custom: false },
  { id: "maria-1a2b3c4d5e", name: "Μαρία <b>", url: "/avatars/user/maria-1a2b3c4d5e.vrm", custom: true, vrm: "1.0",
    author: "Α.", licence: "CC_BY", mb: 12.5, warnings: ["Λείπουν δάχτυλα"] },
];

test("only .vrm under the size limit is sent; .glb gets an honest reason", () => {
  assert.equal(checkLocalFile({ name: "a.VRM", size: 1000 }), "");
  assert.match(checkLocalFile({ name: "a.glb", size: 1000 }), /χωρίς VRM/);
  assert.match(checkLocalFile({ name: "a.fbx", size: 1000 }), /μόνο αρχεία \.vrm/);
  assert.match(checkLocalFile({ name: "a.vrm", size: 65 * 1024 * 1024 }), /64 MB/);
  assert.match(checkLocalFile({ name: "a.vrm", size: 0 }), /άδειο/);
});

test("the saved choice is honoured; a removed character falls back to the default", () => {
  assert.equal(selectedValue(LIST, "/avatars/user/maria-1a2b3c4d5e.vrm"), "/avatars/user/maria-1a2b3c4d5e.vrm");
  assert.equal(selectedValue(LIST, "/avatars/user/gone.vrm"), "/avatars/default.vrm");
  assert.equal(selectedValue(LIST, ""), "/avatars/default.vrm");
  assert.equal(selectedValue(LIST, "none"), "none");
  assert.equal(selectedValue([], ""), "none");
  assert.equal(selectedValue([LIST[1]], ""), "none", "an own character is never shown as chosen unless it was chosen");
});

test("list: labelled radios, escaped names, replace/remove only for custom characters, a no-character option", () => {
  const html = renderList(LIST, "/avatars/user/maria-1a2b3c4d5e.vrm");
  assert.match(html, /Μαρία &lt;b&gt;/);
  assert.doesNotMatch(html, /Μαρία <b>/);
  assert.equal((html.match(/data-av-act="remove"/g) || []).length, 1);
  assert.equal((html.match(/data-av-act="preview"/g) || []).length, 2);
  assert.match(html, /id="av-1" value="\/avatars\/user\/maria-1a2b3c4d5e\.vrm" checked/);
  assert.match(html, /value="none"/);
  assert.match(html, /aria-label="Διαγραφή: Μαρία &lt;b&gt;"/);
  assert.match(html, /avatar-warn/);
  const ids = [...html.matchAll(/<input[^>]*id="([^"]+)"/g)].map((m) => m[1]);
  ids.forEach((id) => assert.match(html, new RegExp(`for="${id}"`)));
});

test("Settings › SignFlow has the character manager wired in", () => {
  const html = fs.readFileSync(path.join(WEB, "settings.html"), "utf8");
  assert.match(html, /<fieldset class="field avatar-box" id="avatar-box">\s*<legend>Χαρακτήρας<\/legend>/);
  assert.match(html, /id="avatar-file" accept="\.vrm"/);
  assert.match(html, /id="avatar-msg"[^>]*role="status"/);
  assert.match(html, /src="\/static\/sign-avatars\.js"/);
});
