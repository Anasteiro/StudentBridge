const $ = (id) => document.getElementById(id);
const send = (type, extra = {}) => chrome.runtime.sendMessage({ target: "background", type, ...extra });

function show(text, err = false) {
  $("msg").textContent = text;
  $("msg").className = err ? "err" : "";
}

chrome.storage.local.get("server").then(({ server }) => server && ($("server").value = server));
$("server").onchange = () => chrome.storage.local.set({ server: $("server").value.trim() });

send("status").then((r) => r && r.tabId && show("● Ενεργό σε μια καρτέλα"));

$("start").onclick = async () => {
  await chrome.storage.local.set({ server: $("server").value.trim() });
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  show("Εκκίνηση…");
  const r = await send("start", { tabId: tab.id });
  if (r && r.ok) {
    show("● Ενεργό. Πάτα play στο βίντεο.");
    setTimeout(() => window.close(), 900);
  } else {
    show(r ? r.error : "Άγνωστο σφάλμα", true);
  }
};

$("stop").onclick = async () => {
  await send("stop");
  show("Σταμάτησε.");
};

// Character list comes from the server (server/signs/avatars/*.vrm).
(async () => {
  const { server, character } = await chrome.storage.local.get(["server", "character"]);
  const base = (server || "http://localhost:8000").replace(/\/$/, "");
  try {
    const list = await (await fetch(`${base}/api/avatars`)).json();
    $("character").replaceChildren(...list.map((a) => new Option(a.name, a.url)), new Option("Χωρίς χαρακτήρα", "none"));
  } catch {
    $("character").append(new Option("Χωρίς χαρακτήρα", "none"));
  }
  if (character) $("character").value = character;
})();
$("character").onchange = () => chrome.storage.local.set({ character: $("character").value });

chrome.storage.local.get("buddy").then(({ buddy }) => ($("buddy").checked = !!buddy));
$("buddy").onchange = () => chrome.storage.local.set({ buddy: $("buddy").checked });
