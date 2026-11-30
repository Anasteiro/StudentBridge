// Keeps a long batch job running at full speed while the tab is hidden, the window minimised or the screen off.
// Browsers slow down or freeze pages nobody is looking at. Four countermeasures, each harmless on its own:
//  1. an inaudible tone: Chrome does not throttle or freeze a tab that is playing audio
//  2. a Web Lock held for the whole job: Chrome does not freeze a page that holds one
//  3. a screen wake lock: the computer does not go to sleep from being idle
//  4. visibility tracking: re-takes the wake lock when the tab comes back (the browser drops it when hidden)
// (feeder.bat additionally opens Chrome with its background-throttling switched off, which is the strongest of the lot.)
export function keepAlive() {
  const st = { audio: false, lock: false, wake: false, stopped: false };
  let ctx = null, osc = null, wake = null, release = null;

  try {
    const AC = globalThis.AudioContext || globalThis.webkitAudioContext;
    if (AC) {
      ctx = new AC();
      osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.frequency.value = 25;   // below what laptop speakers and most headphones reproduce
      gain.gain.value = 0.002;    // about -54 dB: far under anything audible, but not pure silence, so it counts as "playing audio"
      osc.connect(gain).connect(ctx.destination);
      osc.start();
      ctx.resume && ctx.resume();
      st.audio = true;
    }
  } catch { /* no audio: the other measures still apply */ }

  try {
    if (globalThis.navigator && navigator.locks) {
      navigator.locks.request("signbridge-feeder", () => new Promise((res) => { release = res; })).catch(() => {});
      st.lock = true;
    }
  } catch { /* ignore */ }

  const takeWake = async () => {
    try {
      if (st.stopped || !navigator.wakeLock || (typeof document !== "undefined" && document.visibilityState !== "visible")) return;
      wake = await navigator.wakeLock.request("screen");
      st.wake = true;
      wake.addEventListener && wake.addEventListener("release", () => { st.wake = false; });
    } catch { /* refused: not fatal */ }
  };
  const onVis = () => {
    if (ctx && ctx.state === "suspended") ctx.resume && ctx.resume();
    if (!st.wake) takeWake();
  };
  try { if (typeof document !== "undefined") document.addEventListener("visibilitychange", onVis); } catch { /* ignore */ }
  takeWake();

  return {
    state: st,
    stop() {
      st.stopped = true;
      try { osc && osc.stop(); ctx && ctx.close(); } catch { /* ignore */ }
      try { release && release(); } catch { /* ignore */ }
      try { wake && wake.release(); } catch { /* ignore */ }
      try { if (typeof document !== "undefined") document.removeEventListener("visibilitychange", onVis); } catch { /* ignore */ }
    },
  };
}
