// Coordinates: popup -> capture tab audio -> offscreen recorder -> server -> panel in the page.
const DEFAULT_SERVER = "http://localhost:8000";

async function getServer() {
  const { server } = await chrome.storage.local.get("server");
  return (server || DEFAULT_SERVER).replace(/\/$/, "");
}

chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
  if (msg.target !== "background") return;
  const run = { start: () => start(msg.tabId), stop: () => stop(), status: () => status() }[msg.type];
  if (!run) return;
  run()
    .then((r) => reply({ ok: true, ...(r || {}) }))
    .catch((e) => reply({ ok: false, error: String(e && e.message ? e.message : e) }));
  return true; // reply asynchronously
});

chrome.tabs.onRemoved.addListener(async (tabId) => {
  const { tabId: active } = await chrome.storage.session.get("tabId");
  if (active === tabId) stop();
});

async function status() {
  const { tabId } = await chrome.storage.session.get("tabId");
  return { tabId: tabId || null };
}

async function ensureOffscreen() {
  const existing = await chrome.runtime.getContexts({ contextTypes: ["OFFSCREEN_DOCUMENT"] });
  if (existing.length) return;
  await chrome.offscreen.createDocument({
    url: "offscreen.html",
    reasons: ["USER_MEDIA"],
    justification: "Record the lecture tab's audio to create captions and signs.",
  });
}

async function start(tabId) {
  const { tabId: current } = await chrome.storage.session.get("tabId");
  if (current) await stop();
  const server = await getServer();
  const health = await fetch(`${server}/api/health`).catch(() => null);
  if (!health || !health.ok) throw new Error("The SignBridge server is not running. Double-click start.bat first.");

  const streamId = await chrome.tabCapture.getMediaStreamId({ targetTabId: tabId });
  await ensureOffscreen();
  await injectPanel(tabId, server);
  await chrome.runtime.sendMessage({ target: "offscreen", type: "start", streamId, tabId, server });
  await chrome.storage.session.set({ tabId });
}

async function stop() {
  const { tabId } = await chrome.storage.session.get("tabId");
  await chrome.runtime.sendMessage({ target: "offscreen", type: "stop" }).catch(() => {});
  const existing = await chrome.runtime.getContexts({ contextTypes: ["OFFSCREEN_DOCUMENT"] });
  if (existing.length) await chrome.offscreen.closeDocument();
  if (tabId) {
    await chrome.scripting
      .executeScript({ target: { tabId }, func: () => document.querySelectorAll("[data-signbridge]").forEach((x) => x.remove()) })
      .catch(() => {});
  }
  await chrome.storage.session.remove("tabId");
}

// Adds a draggable, resizable floating panel to the page. The panel itself is an
// extension page in an iframe, so the website's own rules can't block it.
async function injectPanel(tabId, server) {
  const { buddy } = await chrome.storage.local.get("buddy");
  const url = chrome.runtime.getURL(`panel.html?tab=${tabId}&server=${encodeURIComponent(server)}${buddy ? "&buddy=1" : ""}`);
  await chrome.scripting.executeScript({
    target: { tabId },
    args: [url, !!buddy],
    func: (panelUrl, buddyMode) => {
      document.querySelectorAll("[data-signbridge]").forEach((n) => n.remove());
      // An unusual tag name and attribute (no "signbridge" id/class): content blockers and page styles
      // that hide floating widgets by name or by shape won't match it.
      const root = document.createElement("sb-" + Math.random().toString(36).slice(2, 8));
      root.setAttribute("data-signbridge", "1");
      const imp = (el, styles) => { for (const [k, v] of Object.entries(styles)) el.style.setProperty(k, v, "important"); };
      Object.assign(root.style, {
        position: "fixed", right: "24px", bottom: "24px", width: "340px", height: "470px",
        zIndex: "2147483647", borderRadius: "14px", overflow: "hidden", background: "#0f1216",
        boxShadow: "0 10px 34px rgba(0,0,0,.45)", resize: "both", minWidth: "220px", minHeight: "260px",
      });
      const bar = document.createElement("div");
      bar.textContent = "⠿  SignBridge";
      Object.assign(bar.style, {
        height: "28px", cursor: "move", font: "600 12px system-ui, sans-serif", color: "#cfd6df",
        background: "#1b2027", display: "flex", alignItems: "center", padding: "0 12px", userSelect: "none",
      });
      const frame = document.createElement("iframe");
      frame.src = panelUrl;
      frame.allow = "autoplay";
      Object.assign(frame.style, { border: "0", width: "100%", height: "calc(100% - 28px)", display: "block" });
      if (buddyMode) {
        // Buddy mode: no box, just the character over the page (slides in from the edge).
        Object.assign(root.style, { background: "transparent", boxShadow: "none", width: "300px", height: "420px",
          transform: "translateX(380px)", transition: "transform .6s cubic-bezier(.2,.9,.3,1.2)" });
        Object.assign(bar.style, { background: "rgba(27,32,39,.55)", borderRadius: "14px", width: "28px", padding: "0",
          justifyContent: "center", opacity: ".35" });
        bar.textContent = "⠿";
        bar.title = "SignBridge: σύρε για μετακίνηση";
        root.addEventListener("mouseenter", () => (bar.style.opacity = "1"));
        root.addEventListener("mouseleave", () => (bar.style.opacity = ".35"));
        frame.setAttribute("allowtransparency", "true");
        frame.style.background = "transparent";
        frame.style.colorScheme = "normal";
        requestAnimationFrame(() => requestAnimationFrame(() => (root.style.transform = "none")));
      }
      root.append(bar, frame);
      document.documentElement.append(root);
      // Re-assert visibility if anything hides it (inline !important beats page styles).
      const keep = () => imp(root, { display: "block", visibility: "visible", opacity: "1", position: "fixed" });
      keep();
      new MutationObserver(() => {
        const c = getComputedStyle(root);
        if (c.display === "none" || c.opacity === "0" || c.visibility === "hidden") keep();
      }).observe(root, { attributes: true, attributeFilter: ["style", "class", "hidden"] });

      bar.addEventListener("pointerdown", (e) => {
        bar.setPointerCapture(e.pointerId);
        const r = root.getBoundingClientRect();
        const sx = e.clientX, sy = e.clientY;
        const move = (ev) => {
          root.style.left = `${r.left + ev.clientX - sx}px`;
          root.style.top = `${r.top + ev.clientY - sy}px`;
          root.style.right = root.style.bottom = "auto";
        };
        bar.addEventListener("pointermove", move);
        bar.addEventListener("pointerup", () => bar.removeEventListener("pointermove", move), { once: true });
      });
    },
  });
}
