// Records what the browser engine (src/engine.js) does on every fixture, frame by frame, so the desktop app's Python
// port (desktop/engine.py) can be held to exactly the same behaviour. Also the calibration result per fixture.
//   node facepilot/tests/make_engine_expected.mjs            -> writes tests/fixtures/engine_expected.json
//   node facepilot/tests/make_engine_expected.mjs --check    -> exit 1 if the file is out of date (used by the tests)
import { readFileSync, writeFileSync } from "node:fs";
import { GestureEngine } from "../src/engine.js";
import { calibrate } from "../src/calibrate.js";

export const SETTINGS = {
  default: {},
  sensitive: { sensitivity: 1 },
  strict: { sensitivity: 0 },
  dwell: { select: "dwell", dwellMs: 800 },
  both: { select: "both" },
  calibrated: { thresholds: { mouth: 0.3, brow: 0.45, jaw: 0.5, eye: 0.5 } },
};

export function expected() {
  const fx = JSON.parse(readFileSync(new URL("./fixtures/frames.json", import.meta.url)));
  const out = { settings: SETTINGS, runs: {}, calibration: {} };
  for (const [name, frames] of Object.entries(fx)) {
    for (const [sname, s] of Object.entries(SETTINGS)) {
      const e = new GestureEngine(s);
      out.runs[`${name}/${sname}`] = frames.map((f, i) => {
        const lost = name === "face_lost" && f.t >= 1 && f.t < 2;
        const o = e.step({ t: f.t, blendshapes: lost ? null : f.bs });
        return [o.direction, o.actions, o.talking, +o.progress.hold.toFixed(9), +o.progress.eyes.toFixed(9),
          +o.progress.dwell.toFixed(9)];
      });
    }
    out.calibration[name] = calibrate(frames.map((f) => f.bs));
  }
  return out;
}

const FILE = new URL("./fixtures/engine_expected.json", import.meta.url);
if (process.argv[1] && import.meta.url.endsWith(process.argv[1].replace(/\\/g, "/").split("/").pop())) {
  const now = JSON.stringify(expected());
  if (process.argv.includes("--check")) {
    const disk = readFileSync(FILE, "utf8");
    if (disk !== now) { console.error("engine_expected.json is out of date: run make_engine_expected.mjs"); process.exit(1); }
  } else {
    writeFileSync(FILE, now);
    console.log("wrote", FILE.pathname);
  }
}
