// Hidden page that streams the tab's audio to the server (raw 16 kHz PCM over a WebSocket).
let stream = null, audioCtx = null, live = null;

chrome.runtime.onMessage.addListener((msg) => {
  if (msg.target !== "offscreen") return;
  if (msg.type === "start") start(msg);
  if (msg.type === "stop") stop();
});

async function start({ streamId, tabId, server }) {
  stop();
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { mandatory: { chromeMediaSource: "tab", chromeMediaSourceId: streamId } },
      video: false,
    });
  } catch (e) {
    return notify(tabId, { type: "error", error: `Audio capture failed: ${e.message}` });
  }
  // Capturing a tab mutes it, so play the audio back to keep the lecture audible.
  audioCtx = new AudioContext();
  audioCtx.createMediaStreamSource(stream).connect(audioCtx.destination);
  live = new LiveStream(stream, server, {
    final: (segment) => notify(tabId, { type: "result", data: { segments: [segment] } }),
    partial: (text, stable) => notify(tabId, { type: "partial", text, stable }),
    status: (text) => notify(tabId, { type: "status", text: text === "busy" ? "Ο server είναι απασχολημένος…" : "Ακούω τη διάλεξη…" }),
    error: (error) => notify(tabId, { type: "error", error }),
  });
  live.start();
  notify(tabId, { type: "status", text: "Σύνδεση με τον server…" });
}

function notify(tabId, payload) {
  chrome.runtime.sendMessage({ target: "panel", tabId, ...payload }).catch(() => {});
}

function stop() {
  live?.stop();
  live = null;
  stream?.getTracks().forEach((t) => t.stop());
  stream = null;
  audioCtx?.close();
  audioCtx = null;
}
