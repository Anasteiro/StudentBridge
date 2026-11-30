(function () {
  "use strict";

  const DOWNLOAD_URLS = Object.freeze({
    windows: "https://github.com/Anasteiro/StudentBridge/releases/download/facepilot-v1.0/FacePilot-Windows-x64.exe",
    ubuntu: "https://github.com/Anasteiro/StudentBridge/releases/download/facepilot-v1.0/FacePilot-Linux-x86_64.AppImage",
    macos: "https://github.com/Anasteiro/StudentBridge/releases/download/facepilot-v1.0/FacePilot-macOS-arm64.zip",
  });

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {DOWNLOAD_URLS: DOWNLOAD_URLS};
  }
  if (typeof document === "undefined") return;

  document.querySelectorAll("[data-download-key]").forEach(function (link) {
    const url = DOWNLOAD_URLS[link.getAttribute("data-download-key")];
    if (!url) throw new Error("Unknown FacePilot download package");
    link.href = url;
  });
})();
