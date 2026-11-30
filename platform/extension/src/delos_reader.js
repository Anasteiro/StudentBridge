/* DelosReader: what the student's Delos lecture page itself shows - title, address, and captions if the page's own
 * video player offers them. The video stays in Delos: we keep a link, never download or re-host the recording.
 *
 * UNVERIFIED: written against standard HTML5 video markup. The real Delos page structure has not been tested.
 */
(function () {
  "use strict";
  if (globalThis.SBDelos) return;

  function text(el) { return (el && el.textContent || "").replace(/\s+/g, " ").trim(); }

  async function readLecture() {
    const meta = n => (document.querySelector(`meta[property="${n}"],meta[name="${n}"]`) || {}).content || "";
    const title = meta("og:title") || text(document.querySelector("h1")) || document.title || "Διάλεξη";
    const crumbs = [...document.querySelectorAll("nav.breadcrumb a, .breadcrumb a, [aria-label*=breadcrumb] a")]
      .map(text).filter(Boolean);
    const videos = document.querySelectorAll("video");
    let captions = "", lang = "";
    for (const t of document.querySelectorAll("video track[src]")) {
      const kind = (t.getAttribute("kind") || "subtitles").toLowerCase();
      if (!["captions", "subtitles"].includes(kind)) continue;
      let u;
      try { u = new URL(t.getAttribute("src"), location.href); } catch (e) { continue; }
      if (u.origin !== location.origin) continue;
      try {
        const res = await fetch(u.href, { credentials: "same-origin" });
        const body = res.ok ? await res.text() : "";
        if (body.trimStart().startsWith("WEBVTT")) { captions = body; lang = t.getAttribute("srclang") || ""; break; }
      } catch (e) { /* no captions, still keep the link */ }
    }
    return {
      institution: location.host,
      url: location.origin + location.pathname + location.search,
      title: title.slice(0, 300),
      course: (crumbs.length > 1 ? crumbs[crumbs.length - 2] : "").slice(0, 300),
      has_video: videos.length > 0,
      captions, captions_lang: lang,
    };
  }

  globalThis.SBDelos = { readLecture };
})();
