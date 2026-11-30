// Node entry for the evaluation tools: the PRODUCTION rig solver (avatar.js solveRig, assignHands) and the
// RTMW/WiLoR hand logic (rtmw_core.js), so Python-side tracking replicas can be converted exactly as the
// feeder converts them. Bundled to tools/eval/rig_node.mjs; reads JSON lines on stdin, writes JSON lines.
import { solveRig, assignHands } from "./avatar.js";
import { assignByLabel } from "./rtmw_core.js";
import * as readline from "node:readline";

const rl = readline.createInterface({ input: process.stdin });
rl.on("line", (line) => {
  if (!line.trim()) return;
  const q = JSON.parse(line);
  const toLm = (a) => (a ? a.map(([x, y, z, v]) => (v === undefined ? { x, y, z } : { x, y, z, visibility: v })) : null);
  const pose = toLm(q.pose), world = toLm(q.poseWorld);
  const found = (q.hands || []).map(toLm);
  const { leftHand, rightHand } = assignByLabel(found, assignHands(pose, found));
  const frame = solveRig({ pose, poseWorld: world, leftHand, rightHand, face: null, mirrored: q.mirrored !== false },
                         { width: q.width, height: q.height });
  const back = (h) => (h ? h.map((p) => [p.x, p.y, p.z || 0]) : null);
  process.stdout.write(JSON.stringify({ frame, right: back(rightHand), left: back(leftHand),
    rightIdx: found.indexOf(rightHand), leftIdx: found.indexOf(leftHand) }) + "\n");
});
