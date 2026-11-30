import * as THREE from "three";
import { SignAvatar } from "./avatar.js";
window.runBack = async (url, t, e) => {
  const el = document.getElementById("a");
  const av = new SignAvatar(el);
  av.renderer.setAnimationLoop(null);
  await av.load(url);
  av.rest();
  av.applyFrame({ a: { Right: { t, e, l: 1.6 } } });
  for (let i = 0; i < 120; i++) {
    for (const [bone, q] of Object.entries(av.target)) { const n = av.vrm.humanoid.getNormalizedBoneNode(bone); if (n) n.quaternion.slerp(q, 0.15); }
    av.armTgt.Right.at = performance.now();
    av.solveArms(0.2); av.vrm.update(1 / 60);
  }
  av.vrm.scene.updateMatrixWorld(true);
  const root = av.vrm.scene, h = av.vrm.humanoid, b = av.body;
  const hp = root.worldToLocal(h.getNormalizedBoneNode("rightHand").getWorldPosition(new THREE.Vector3()));
  const ep = root.worldToLocal(h.getNormalizedBoneNode("rightLowerArm").getWorldPosition(new THREE.Vector3()));
  const c = (v) => +v.clone().sub(b.c).dot(b.fwd).toFixed(2);
  av.renderer.render(av.scene, av.camera);
  return { handFwd: c(hp), elbowFwd: c(ep), front: +b.front.toFixed(2), png: av.renderer.domElement.toDataURL() };
};
