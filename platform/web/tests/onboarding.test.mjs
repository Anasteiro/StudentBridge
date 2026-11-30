import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { NEEDS_META, computeOnboardingPatch } = require("../sb-onboarding.js");

test("onboarding offers all five accessibility needs in Greek", () => {
  const ids = NEEDS_META.map(m => m.id);
  assert.deepEqual(ids, ["dyslexia", "adhd", "deaf", "lowvision", "motor"]);
});

test("dyslexia selects cream theme, dyslexia reading profile, 1.1 scale", () => {
  const res = computeOnboardingPatch(["dyslexia"]);
  assert.equal(res.patch.reading_profile, "dyslexia");
  assert.equal(res.patch.theme, "cream");
  assert.equal(res.patch.font_scale, 1.1);
  assert.equal(res.patch.sign.enabled, false);
  assert.equal(res.patch.onboarded, true);
});

test("lowvision overrides dyslexia theme/scale to high contrast and 1.3 scale", () => {
  const res = computeOnboardingPatch(["dyslexia", "lowvision"]);
  assert.equal(res.patch.reading_profile, "lowvision");
  assert.equal(res.patch.theme, "contrast");
  assert.equal(res.patch.font_scale, 1.3);
  assert.deepEqual(res.patch.needs, ["dyslexia", "lowvision"]);
});

test("deaf turns on SignBridge signer", () => {
  const res = computeOnboardingPatch(["deaf"]);
  assert.equal(res.patch.sign.enabled, true);
  assert.equal(res.patch.reading_profile, "clean");
});

test("motor offers FacePilot without enabling camera until explicitly opted in", () => {
  const offered = computeOnboardingPatch(["motor"], { enableFacePilot: false });
  assert.equal(offered.offerFacePilot, true);
  assert.equal(offered.patch.facepilot.enabled, false);

  const optedIn = computeOnboardingPatch(["motor"], { enableFacePilot: true });
  assert.equal(optedIn.offerFacePilot, true);
  assert.equal(optedIn.patch.facepilot.enabled, true);
});

test("empty selection stays clean and marks onboarded", () => {
  const res = computeOnboardingPatch([]);
  assert.deepEqual(res.patch.needs, []);
  assert.equal(res.patch.reading_profile, "clean");
  assert.equal(res.patch.onboarded, true);
});
