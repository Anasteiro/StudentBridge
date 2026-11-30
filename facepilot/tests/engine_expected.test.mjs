// The recording the desktop app is held to must match today's engine.js (change engine.js → regenerate it).
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { expected } from "./make_engine_expected.mjs";

test("engine_expected.json is what engine.js does now", () => {
  const disk = readFileSync(new URL("./fixtures/engine_expected.json", import.meta.url), "utf8");
  assert.equal(disk, JSON.stringify(expected()), "run: node facepilot/tests/make_engine_expected.mjs");
});
