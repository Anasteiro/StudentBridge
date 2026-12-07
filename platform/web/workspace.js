/* Lesson workspace: the lecture (video or caption clock) with its captions, the notes that match what is being said
   (highlighted from the alignment, SPEC §6), and the signer (SignBridge /embed, SPEC §3).
   A video file from the student's computer is played in the browser only; it is never uploaded. */
(function () {
  "use strict";

  var UNCLEAR_LABEL = "Λέξη που δεν αναγνωρίστηκε καθαρά";

  function localEsc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c];
    });
  }

  function unclearChip() {
    return '<span class="w unclear" role="img" title="' + UNCLEAR_LABEL + '" aria-label="' + UNCLEAR_LABEL + '">?</span>';
  }

  function renderSignNote(m, showSpelled) {
    if (!m || typeof m !== "object") return "";
    if (m.type === "sb.error") {
      return "Η νοηματική δεν απάντησε: " + localEsc(m.message || "");
    }
    if ((m.type === "caption" || m.type === "sb.caption") && (m.reason === "unclear" || m.word === "?")) {
      return unclearChip() + ' <span class="muted">' + UNCLEAR_LABEL + "</span>";
    }
    if (m.type === "sb.done") {
      var notes = Array.isArray(m.notes) ? m.notes : [];
      var unclear = notes.filter(function (n) { return n && (n.reason === "unclear" || n.word === "?"); });
      var odd = showSpelled ? notes.filter(function (n) { return n && n.kind !== "sign" && n.reason !== "unclear" && n.word !== "?"; }) : [];
      var parts = [];
      if (unclear.length) {
        parts.push(unclearChip() + ' <span class="muted">' + UNCLEAR_LABEL + (unclear.length > 1 ? " (×" + unclear.length + ")" : "") + "</span>");
      }
      if (odd.length) {
        parts.push("Χωρίς νόημα στη βιβλιοθήκη: " + odd.map(function (n) {
          return '<span class="w ' + localEsc(n.kind) + '">' + localEsc(n.word) + "</span>";
        }).join(""));
      }
      return parts.join(" · ");
    }
    return "";
  }

  function orderMaterials(materials, alignMaterials) {
    var list = Array.isArray(materials) ? materials.slice() : [];
    var alignOrder = Array.isArray(alignMaterials) ? alignMaterials : [];
    var rank = {};
    alignOrder.forEach(function (id, idx) { if (rank[id] === undefined) rank[id] = idx; });
    var primaryIds = {};
    alignOrder.forEach(function (id) { primaryIds[id] = true; });
    list.forEach(function (m) { if (m && m.primary) primaryIds[m.id] = true; });
    var indexed = list.map(function (m, idx) { return {m: m, idx: idx}; });
    indexed.sort(function (a, b) {
      var ra = rank[a.m.id] !== undefined ? rank[a.m.id] : (a.m.primary ? 1000 : 2000);
      var rb = rank[b.m.id] !== undefined ? rank[b.m.id] : (b.m.primary ? 1000 : 2000);
      return ra !== rb ? ra - rb : a.idx - b.idx;
    });
    var ordered = indexed.map(function (x) { return x.m; });
    var firstPrimary = ordered.filter(function (m) { return primaryIds[m.id] && !m.error && !m.hidden; })[0] || null;
    return {ordered: ordered, primaryIds: primaryIds, firstPrimary: firstPrimary};
  }

  function isPageSection(section) {
    return /^(Σελίδ(α|ες)|Slides?|Pages?)\s+\d/i.test(String(section || "").trim());
  }

  function isTitleSlide(matBlocks) {
    if (!Array.isArray(matBlocks) || matBlocks.length < 2) return false;
    var firstSec = String(matBlocks[0].section || "").trim();
    if (!/^(Σελίδα|Slide|Page)\s+1$/i.test(firstSec)) return false;
    var secBlocks = matBlocks.filter(function (b) { return String(b.section || "").trim() === firstSec; });
    if (secBlocks.length !== 1) return false;
    var b = secBlocks[0];
    if (b.kind !== "paragraph") return false;
    var tx = String(b.text || "").trim();
    if (!tx || tx.length > 240) return false;
    if (/[=∈⇔∀∃∑∫≤≥]/.test(tx)) return false;
    return true;
  }

  function videoPlaceholderHtml(state, title, pageUrl) {
    var t = localEsc(title || "Διάλεξη");
    var link = pageUrl ? '<a class="btn small-btn" href="' + localEsc(pageUrl) + '" target="_blank" rel="noopener">Άνοιγμα στο Uniflix ↗</a>' : "";
    var pick = '<label class="btn small-btn"><input type="file" id="vfile-ph" accept="video/*" class="sr-only">Τοπικό βίντεο</label>';
    if (state === "loading") {
      return '<div class="vid-ph is-loading" role="status">' +
        '<span class="vid-ph-tag">Βίντεο διάλεξης</span>' +
        '<p class="vid-ph-title">' + t + "</p>" +
        '<p class="vid-ph-desc">Φόρτωση βίντεο από το Uniflix ΕΚΠΑ…</p>' +
        "</div>";
    }
    if (state === "external") {
      return '<div class="vid-ph">' +
        '<span class="vid-ph-tag">Βίντεο στην πηγή</span>' +
        '<p class="vid-ph-title">' + t + "</p>" +
        '<p class="vid-ph-desc">Το βίντεο μένει στην πηγή του — η νοηματική και οι σημειώσεις ακολουθούν τον χρόνο της διάλεξης.</p>' +
        '<div class="vid-ph-acts">' + link + pick + "</div>" +
        "</div>";
    }
    return '<div class="vid-ph is-offline" role="status">' +
      '<span class="vid-ph-tag">Βίντεο μη διαθέσιμο τώρα</span>' +
      '<p class="vid-ph-title">' + t + "</p>" +
      '<p class="vid-ph-desc">Η διεύθυνση του Uniflix έληξε ή δεν υπάρχει σύνδεση — η νοηματική και οι σημειώσεις δουλεύουν κανονικά τοπικά.</p>' +
      '<div class="vid-ph-acts"><button type="button" class="small-btn primary" id="vid-retry" data-sb-target>Επανάληψη</button>' + link + pick + "</div>" +
      "</div>";
  }

  function createSignerReconnector(opts) {
    var checkSign = opts.checkSign;
    var onAvailable = opts.onAvailable;
    var intervalMs = Number(opts.intervalMs) || 5000;
    var setTimer = opts.setTimer || setTimeout;
    var clearTimer = opts.clearTimer || clearTimeout;
    var timer = null;
    var active = false;
    var inFlight = false;

    function stop() {
      active = false;
      if (timer !== null) { clearTimer(timer); timer = null; }
    }
    function schedule() {
      if (!active) return;
      if (timer !== null) clearTimer(timer);
      timer = setTimer(tick, intervalMs);
    }
    function tick() {
      timer = null;
      if (!active || inFlight) return;
      inFlight = true;
      Promise.resolve().then(function () { return checkSign(); }).then(function (st) {
        inFlight = false;
        if (!active) return;
        if (st && st.available) {
          stop();
          onAvailable(st);
        } else {
          schedule();
        }
      }).catch(function () {
        inFlight = false;
        if (active) schedule();
      });
    }
    function start() {
      if (active) return;
      active = true;
      schedule();
    }
    return {start: start, stop: stop, isActive: function () { return active; }};
  }

  function createVideoRecovery(opts) {
    var fetchLesson = opts.fetchLesson;
    var onResume = opts.onResume;
    var onGiveUp = opts.onGiveUp;
    var retried = false;

    function reset() { retried = false; }
    function handleError(resumeAt, wasPlaying) {
      if (retried) {
        onGiveUp();
        return Promise.resolve(false);
      }
      retried = true;
      return Promise.resolve().then(function () { return fetchLesson(); }).then(function (lesson) {
        var src = lesson && lesson.video && lesson.video.src;
        if (!src) {
          onGiveUp();
          return false;
        }
        onResume(src, Math.max(0, Number(resumeAt) || 0), !!wasPlaying, lesson);
        return true;
      }).catch(function () {
        onGiveUp();
        return false;
      });
    }
    return {handleError: handleError, reset: reset, hasRetried: function () { return retried; }};
  }

  /* «/workspace/<id>#t=597» or «#t=9:57» opens the lecture at that second (W3C media-fragment style), so a
     presenter can link straight to the chosen demo moment. Anything else: 0. */
  function startFromHash(hash) {
    var m = /(?:^#|&)t=(?:(\d{1,2}):)?(\d{1,5})(?:\.\d+)?(?:&|$)/.exec(String(hash || ""));
    if (!m) return 0;
    var sec = (m[1] ? Number(m[1]) * 60 : 0) + Number(m[2]);
    return sec > 0 && sec < 6 * 3600 ? sec : 0;
  }

  function cueIndexAt(cues, t, partial) {
    if (!cues || !cues.length) return -1;
    if (partial && t > cues[cues.length - 1].end + 4) return -1;
    var lo = 0, hi = cues.length - 1, best = -1;
    while (lo <= hi) { var mid = (lo + hi) >> 1; if (cues[mid].start <= t) { best = mid; lo = mid + 1; } else hi = mid - 1; }
    return best;
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      startFromHash: startFromHash,
      cueIndexAt: cueIndexAt,
      UNCLEAR_LABEL: UNCLEAR_LABEL,
      renderSignNote: renderSignNote,
      orderMaterials: orderMaterials,
      isPageSection: isPageSection,
      isTitleSlide: isTitleSlide,
      videoPlaceholderHtml: videoPlaceholderHtml,
      createSignerReconnector: createSignerReconnector,
      createVideoRecovery: createVideoRecovery,
    };
  }

  if (typeof document === "undefined" || typeof window === "undefined") return;

  var $ = function (id) { return document.getElementById(id); };
  var SB = window.StudentBridge, esc = SB.esc;
  var lessonId = decodeURIComponent(location.pathname.split("/").pop());
  var reduced = matchMedia("(prefers-reduced-motion: reduce)");
  var S = {cues: [], blocks: [], align: {}, cue: -1, block: null, video: null, duration: 0,
           playing: false, t: 0, base: 0, sign: false, adapted: false, signer: null, signReady: false, signOrigin: "",
           userScrolled: 0, jobs: {}, loaded: false, shownTitle: "", vidTimer: null, captionsInProgress: false};

  var ICO_PLAY = '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4l15 8-15 8z"/></svg>';
  var ICO_PAUSE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg>';

  function fmt(s) { s = Math.max(0, s || 0); return Math.floor(s / 60) + ":" + String(Math.floor(s % 60)).padStart(2, "0"); }
  function fmtLessonDate(iso) {
    if (!iso) return "";
    var d = new Date(iso + "T12:00:00");
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleDateString("el-GR", {day: "numeric", month: "short", year: "numeric"});
  }

  /* ------------------------------------------------------------------ clock: the video, or a timer over the captions */
  function now() {
    if (S.video) return S.video.currentTime;
    return S.playing ? S.t + (performance.now() - S.base) / 1000 : S.t;
  }
  function play() {
    if (S.video) {
      var pr = S.video.play();
      if (pr && pr.catch) pr.catch(function () {});
    } else { S.base = performance.now(); S.playing = true; }
    S.playing = true; drawPlay();
  }
  function pause() {
    if (S.video) S.video.pause(); else { S.t = now(); }
    S.playing = false; drawPlay();
  }
  function seek(sec) {
    sec = Math.max(0, Math.min(S.duration || sec, sec));
    if (S.video) S.video.currentTime = sec; else { S.t = sec; S.base = performance.now(); }
    S.cue = -2;
    signStop();
    tick();
  }
  function drawPlay() {
    $("play").innerHTML = (S.playing ? ICO_PAUSE : ICO_PLAY) + "<span>" + (S.playing ? "Παύση" : "Αναπαραγωγή") + "</span>";
    $("play").setAttribute("aria-label", S.playing ? "Παύση διάλεξης" : "Αναπαραγωγή διάλεξης");
  }
  drawPlay();
  $("play").onclick = function () { S.playing ? pause() : play(); };
  $("seek").addEventListener("input", function () { seek(Number($("seek").value)); });

  var videoRecovery = createVideoRecovery({
    fetchLesson: function () {
      return fetch("/api/lessons/" + encodeURIComponent(lessonId)).then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      });
    },
    onResume: function (src, resumeAt, wasPlaying) {
      S.t = resumeAt;
      useVideo(src, $("vid-src").innerHTML, {resumeAt: resumeAt, autoPlay: wasPlaying});
    },
    onGiveUp: function () {
      showVideoPlaceholder("offline");
      $("vid-src").innerHTML = "Βίντεο μη διαθέσιμο τώρα" +
        (S.page ? ' · <a href="' + esc(S.page) + '" target="_blank" rel="noopener">Uniflix ↗</a>' : "");
    },
  });

  function showVideoPlaceholder(state) {
    var box = $("vid-ph");
    if (!box) {
      box = document.createElement("div");
      box.id = "vid-ph";
      box.className = "vid-ph-wrap";
      $("player").appendChild(box);
    }
    box.hidden = false;
    box.innerHTML = videoPlaceholderHtml(state, S.shownTitle, S.page);
    $("player").classList.remove("has-frame");
    if (S.video) S.video.hidden = true;
    var rb = $("vid-retry");
    if (rb) rb.onclick = function () { videoRecovery.reset(); loadLesson(); };
    var fp = $("vfile-ph");
    if (fp) fp.onchange = function () {
      var f = fp.files && fp.files[0];
      if (f) { videoRecovery.reset(); useVideo(URL.createObjectURL(f), esc(f.name)); }
    };
  }

  function useVideo(src, label, opts) {
    var o = opts || {};
    clearTimeout(S.vidTimer);
    var v = document.createElement("video");
    v.src = src;
    v.preload = "auto";
    v.hidden = true;
    v.setAttribute("playsinline", "");
    v.setAttribute("aria-label", "Βίντεο της διάλεξης");
    var resumed = false;
    function onReady() {
      if (S.video !== v) return;
      clearTimeout(S.vidTimer);
      if (!resumed && o.resumeAt > 0) {
        resumed = true;
        try { v.currentTime = o.resumeAt; } catch (e) {}
      }
      v.hidden = false;
      $("player").classList.add("has-frame");
      if ($("vid-ph")) $("vid-ph").hidden = true;
      if (o.autoPlay) {
        var pr = v.play();
        if (pr && pr.catch) pr.catch(function () {});
      }
    }
    v.addEventListener("loadedmetadata", function () {
      S.duration = Math.max(S.duration, v.duration || 0); $("seek").max = S.duration || 1;
      if (o.resumeAt > 0) { try { v.currentTime = o.resumeAt; } catch (e) {} }
      tick();
    });
    v.addEventListener("loadeddata", onReady);
    v.addEventListener("canplay", onReady);
    v.addEventListener("play", function () { S.playing = true; drawPlay(); });
    v.addEventListener("pause", function () { S.playing = false; drawPlay(); });
    v.addEventListener("error", function () {
      if (S.video === v) {
        clearTimeout(S.vidTimer);
        var resumeAt = v.currentTime || S.t || 0;
        var wasPlaying = S.playing;
        S.video = null;
        v.remove();
        if (S.kind === "uniflix" && !videoRecovery.hasRetried()) {
          showVideoPlaceholder("loading");
          videoRecovery.handleError(resumeAt, wasPlaying);
        } else {
          videoRecovery.handleError(resumeAt, wasPlaying);
        }
      }
    });
    v.currentTime = o.resumeAt > 0 ? o.resumeAt : S.t;
    var old = $("clock") || S.video;
    if (old) old.replaceWith(v);
    else $("player").prepend(v);
    v.id = "clock-video";
    S.video = v;
    $("player").classList.add("has-video");
    showVideoPlaceholder("loading");
    if (label) $("vid-src").innerHTML = label;
    // If the remote Uniflix stream stalls without producing a frame, recover once then show calm placeholder.
    S.vidTimer = setTimeout(function () {
      if (S.video === v && v.readyState < 2) {
        var resumeAt = v.currentTime || S.t || 0;
        var wasPlaying = S.playing;
        if (S.kind === "uniflix" && !videoRecovery.hasRetried()) {
          S.video = null;
          v.remove();
          videoRecovery.handleError(resumeAt, wasPlaying);
        } else {
          showVideoPlaceholder("offline");
        }
      }
    }, 8000);
  }
  $("vfile").onchange = function () {
    var f = $("vfile").files[0];
    if (f) useVideo(URL.createObjectURL(f), esc(f.name));
  };

  /* ------------------------------------------------------------------ captions made on this computer (Uniflix) */
  function captionsPanel(state) {
    var box = $("mkcap");
    if (!box) {
      box = document.createElement("div");
      box.id = "mkcap";
      box.className = "mkcap";
      $("cues-box").prepend(box);
    }
    if (state.state === "done") { S.captionsInProgress = false; box.remove(); reload(); return; }
    var mins = S.lessonSeconds ? Math.round(S.lessonSeconds / 60) : 0;
    if (state.state === "none" || state.state === "error" || state.state === "cancelled") {
      S.captionsInProgress = false;
      box.innerHTML = '<p class="mkcap-title">Η νοηματική δεν είναι ακόμα έτοιμη για αυτή τη διάλεξη</p>' +
        "<p>Ο χαρακτήρας ΕΝΓ ακολουθεί την ομιλία του διδάσκοντα. Ετοιμάζεται μία φορά, τοπικά.</p>" +
        '<p class="hint">Σε αυτόν τον υπολογιστή' + (mins ? " (περίπου " + mins + " λεπτά ομιλίας)" : "") +
        ". Ο ήχος δεν φεύγει πουθενά. Κείμενο από την ομιλία δεν εμφανίζεται πουθενά.</p>" +
        (state.state === "error" ? '<p class="formmsg">' + esc(state.label || "Η προετοιμασία νοηματικής σταμάτησε.") + "</p>" : "") +
        '<div><button type="button" class="primary small-btn" id="mkcap-go" data-sb-target>Προετοιμασία νοηματικής</button></div>';
      $("mkcap-go").onclick = function () {
        $("mkcap-go").disabled = true;
        fetch("/api/lessons/" + encodeURIComponent(lessonId) + "/captions", {method: "POST"})
          .then(function (r) { return r.json().then(function (b) { if (!r.ok) throw new Error(b.detail); return b; }); })
          .then(function (st) { captionsPanel(st); pollCaptions(); })
          .catch(function (e) { captionsPanel({state: "error", label: e.message}); });
      };
      return;
    }
    S.captionsInProgress = true;
    if (Array.isArray(state.cues) && state.cues.length > S.cues.length) {
      S.cues = state.cues;
      S.duration = Math.max(S.duration, state.duration || 0, S.cues[S.cues.length - 1].end);
      $("seek").max = S.duration || 1;
      if ($("cues-loading")) $("cues-loading").hidden = true;
      if ($("nocues")) $("nocues").remove();
      autoNote({captions_auto: true});
      tick();
    }
    var readyHint = S.cues.length
      ? " Μπορείς να πατήσεις Αναπαραγωγή τώρα — τα έτοιμα τμήματα νοηματίζονται ήδη."
      : " Μπορείς να βλέπεις το βίντεο στο μεταξύ.";
    box.innerHTML = '<p class="mkcap-title">Προετοιμασία νοηματικής…</p><progress max="1" value="' + (state.progress || 0) +
      '"></progress><p class="hint" role="status">' + esc(state.label || "Αναγνώριση ομιλίας") + " · " + Math.round((state.progress || 0) * 100) +
      "%." + readyHint + "</p>";
  }
  function pollCaptions() {
    fetch("/api/lessons/" + encodeURIComponent(lessonId) + "/captions").then(function (r) { return r.json(); }).then(function (st) {
      captionsPanel(st);
      if (st.state !== "done" && st.state !== "none" && st.state !== "error" && st.state !== "cancelled") setTimeout(pollCaptions, 2000);
    }).catch(function () { setTimeout(pollCaptions, 4000); });
  }
  function reload() {
    fetch("/api/lessons/" + encodeURIComponent(lessonId) + "/content").then(function (r) { return r.json(); }).then(function (c) {
      var prevText = (S.cue >= 0 && S.cues[S.cue]) ? S.cues[S.cue].text : "";
      S.cues = c.cues; S.blocks = c.blocks; S.align = c.alignment;
      if (S.cues.length) S.duration = Math.max(S.duration, S.cues[S.cues.length - 1].end);
      var ni = cueAt(now());
      S.cue = (ni >= 0 && S.cues[ni] && S.cues[ni].text === prevText) ? ni : -2;
      S.block = null;
      drawCues(); drawNotes(c.materials); autoNote(c.lesson); tick();
    });
  }
  function autoNote(l) {
    var n = $("autonote");
    if (l.captions_auto && !n) {
      n = document.createElement("p");
      n.id = "autonote"; n.className = "autonote";
      n.textContent = "Η νοηματική ακολουθεί την ομιλία όπως την αναγνωρίζει ο υπολογιστής: ειδικοί όροι μπορεί να αποδοθούν λάθος.";
      $("cues-box").prepend(n);
    }
  }

  /* ------------------------------------------------------------------ the tick */
  function cueAt(t) {
    return cueIndexAt(S.cues, t, S.captionsInProgress);
  }
  function blockAt(t) {
    var cur = null;
    (S.align.blocks || []).forEach(function (b) { if (b.start !== null && b.start <= t && (cur === null || b.start >= cur.start)) cur = b; });
    return cur && t < cur.end + 2 ? cur.block_id : null;
  }
  function follow(el, box) {
    if (!el || Date.now() - S.userScrolled < 4000) return;
    var b = box.getBoundingClientRect(), r = el.getBoundingClientRect();
    if (r.top < b.top + 40 || r.bottom > b.bottom - 40)
      box.scrollTo({top: box.scrollTop + r.top - b.top - b.height / 3, behavior: reduced.matches ? "auto" : "smooth"});
  }
  ["cues-box", "notes-box"].forEach(function (id) {
    $(id).addEventListener("wheel", function () { S.userScrolled = Date.now(); }, {passive: true});
    $(id).addEventListener("touchmove", function () { S.userScrolled = Date.now(); }, {passive: true});
  });

  var lastSave = 0;
  function tick() {
    if (!S.loaded) return;
    var t = now();
    if (!S.video && S.playing && S.duration && t >= S.duration) { S.t = S.duration; pause(); }
    $("time").textContent = fmt(t) + " / " + fmt(S.duration);
    if (!S.video && $("clock-t")) $("clock-t").textContent = fmt(t);
    $("seek").value = t;
    var i = cueAt(t);
    if (i !== S.cue) {
      var old = document.querySelector("#cues li.is-now");
      if (old) old.classList.remove("is-now");
      var c = S.cues[i], li = i >= 0 ? $("cue-" + i) : null;
      if (li) { li.classList.add("is-now"); follow(li, $("cues-box")); }
      // Subtitles are never shown (owner: scientific terms are misrecognised); they only drive the signer.
      if (c && S.playing) signSay(i, c.text);
      S.cue = i;
    }
    var b = blockAt(t);
    if (b !== S.block) {
      var ob = document.querySelector(".blk.is-now");
      if (ob) ob.classList.remove("is-now");
      var nb = b ? $("blk-" + b) : null;
      if (nb) {
        var det = nb.closest && nb.closest("details");
        if (det && !det.open) det.open = true;
        nb.classList.add("is-now");
        if (!S.adapted) follow(nb, $("notes-box"));
      }
      S.block = b;
    }
    if (Date.now() - lastSave > 3000) {
      lastSave = Date.now();
      try { localStorage.setItem("sb.pos." + lessonId, String(Math.floor(t))); } catch (e) {}
    }
  }
  setInterval(tick, 200);

  /* ------------------------------------------------------------------ drawing */
  function drawCues() {
    if ($("cues-loading")) $("cues-loading").hidden = true;
    $("cues").innerHTML = "";        // no subtitle text on screen (owner); cues still drive the signer and J/K
    var none = $("nocues");
    if (!S.cues.length && S.kind !== "uniflix" && !none) {
      none = document.createElement("div"); none.id = "nocues"; none.className = "empty";
      none.innerHTML = "<p><strong>Η νοηματική δεν είναι έτοιμη για αυτή τη διάλεξη.</strong></p><p class=\"small\">Χρειάζεται ένα αρχείο .vtt ή .srt της διάλεξης στη σελίδα «Τα μαθήματά μου».</p>";
      $("cues-box").appendChild(none);
    } else if (S.cues.length && none) none.remove();
  }
  $("cues").addEventListener("click", function (e) {
    var li = e.target.closest("li[data-t]");
    if (li) { S.userScrolled = 0; seek(Number(li.getAttribute("data-t"))); }
  });

  function blockHtml(b, a) {
    var body;
    if (b.kind === "heading") return '<h3 id="blk-' + esc(b.block_id) + '" class="blk">' + esc(b.text) + "</h3>";
    if (b.kind === "list") body = "<ul>" + b.items.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>";
    else if (b.kind === "table") body = "<pre>" + esc(b.text) + "</pre>";
    else if (b.kind === "image") body = "<p><em>Εικόνα:</em> " + esc(b.text) + "</p>";
    else body = "<p>" + esc(b.text) + "</p>";
    var jump = a && a.start !== null ? '<button type="button" class="jump quiet" data-t="' + a.start + '">Στο ' + fmt(a.start) + "</button>" : "";
    var cmp = "";   // the 4-profile page was removed (owner): profiles live inside ClearNotes
    var acts = (jump || cmp) ? '<span class="blk-acts">' + jump + cmp + "</span>" : "";
    return '<div id="blk-' + esc(b.block_id) + '" class="blk ' + esc(b.kind) + (b.literal ? " literal" : "") +
      (a && a.start === null ? " unsynced" : "") + '">' + body + acts + "</div>";
  }
  function drawNotes(materials) {
    if ($("notes-loading")) $("notes-loading").hidden = true;
    var hiddenPersonal = materials.filter(function (m) { return m.hidden === "personal"; });
    var pn = $("privacy-note");
    if (hiddenPersonal.length) {
      pn.hidden = false;
      pn.textContent = hiddenPersonal.length === 1
        ? "1 αρχείο με λίστες φοιτητών δεν εμφανίζεται εδώ (μένει στη βιβλιοθήκη)."
        : hiddenPersonal.length + " αρχεία με λίστες φοιτητών δεν εμφανίζονται εδώ (μένουν στη βιβλιοθήκη).";
    } else {
      pn.hidden = true;
    }

    var byId = {};
    (S.align.blocks || []).forEach(function (a) { byId[a.block_id] = a; });
    var ord = orderMaterials(materials, S.align && S.align.materials);
    var orderedMats = ord.ordered, primaryIds = ord.primaryIds;
    var titles = {};
    orderedMats.forEach(function (m) { titles[m.id] = m.title; });
    var blocksByMat = {};
    S.blocks.forEach(function (b) {
      (blocksByMat[b.material] = blocksByMat[b.material] || []).push(b);
    });
    var hasPrimary = Object.keys(primaryIds).length > 0;

    function renderMaterialDeck(matId) {
      var list = blocksByMat[matId] || [];
      if (!list.length) return "";
      var titleSlide = isTitleSlide(list);
      var out = '<div class="deck-head" id="mat-' + esc(matId) + '">' +
        '<p class="mat">' + esc(titles[matId] || "") +
        (primaryIds[matId] ? ' <span class="badge ok">Διαφάνειες διάλεξης</span>' : "") + "</p>";
      var startIdx = 0;
      if (titleSlide) {
        var tb = list[0];
        out += '<p class="deck-cover" id="blk-' + esc(tb.block_id) + '">' + esc(tb.text) + "</p>";
        startIdx = 1;
      }
      out += "</div>";
      var lastSec = null;
      for (var i = startIdx; i < list.length; i++) {
        var b = list[i];
        if (b.section !== lastSec && b.kind !== "heading") {
          var cls = isPageSection(b.section) ? ' class="page-sec"' : "";
          out += "<h3" + cls + ">" + esc(b.section) + "</h3>";
        }
        lastSec = b.section;
        out += blockHtml(b, byId[b.block_id]);
      }
      return out;
    }

    var html = "";
    if (hasPrimary) {
      var primMats = orderedMats.filter(function (m) { return !!primaryIds[m.id] && (blocksByMat[m.id] || []).length; });
      var otherMats = orderedMats.filter(function (m) { return !primaryIds[m.id] && (blocksByMat[m.id] || []).length; });
      html = primMats.map(function (m) { return renderMaterialDeck(m.id); }).join("");
      if (otherMats.length) {
        html += '<details class="other-mats" id="other-mats"><summary>Άλλα αρχεία του μαθήματος (' + otherMats.length + ")</summary>" +
          '<div class="other-mats-body">' + otherMats.map(function (m) { return renderMaterialDeck(m.id); }).join("") + "</div></details>";
      }
    } else {
      html = orderedMats.map(function (m) { return renderMaterialDeck(m.id); }).join("");
    }
    // Owner: the notes column took the room from the video. Hidden by default; the toggle shows it, and
    // only exists when there is something to show.
    $("t-notes").hidden = !html;
    if (!html) setNotes(false);
    $("notes").innerHTML = html ||
      '<div class="empty"><p><strong>Δεν υπάρχουν σημειώσεις ή διαφάνειες σε αυτό το μάθημα.</strong></p><p class="small">Μπορείς να ανεβάσεις αρχεία PDF, PowerPoint ή Word από τη σελίδα <a href="/library">Τα μαθήματά μου</a>.</p></div>';

    var cov = S.align.coverage || 0, n = (S.align.blocks || []).filter(function (a) { return a.start !== null; }).length;
    $("legend").textContent = !S.cues.length ? "" : n ?
      "Με κίτρινο σημειώνεται ό,τι λέγεται αυτή τη στιγμή · " + n + " από " + S.blocks.length + " ενότητες συγχρονίστηκαν (" +
      Math.round(cov * 100) + "%). Οι υπόλοιπες μένουν χωρίς χρόνο για ακρίβεια."
      : "Οι σημειώσεις δεν αντιστοιχίστηκαν με βεβαιότητα στη διάλεξη, οπότε προβάλλονται χωρίς αυτόματο συγχρονισμό.";

    var pick = orderedMats.filter(function (m) { return !m.error && !m.hidden; });
    $("mat").innerHTML = pick.map(function (m) {
      return '<option value="' + esc(m.id) + '">' + esc(m.title) + (primaryIds[m.id] ? " (διάλεξη)" : "") + "</option>";
    }).join("");
    $("mat-pick").hidden = pick.length < 2;
    if (ord.firstPrimary) {
      $("mat").value = ord.firstPrimary.id;
    }
    if ($("notes-box")) $("notes-box").scrollTop = 0;
  }
  $("notes").addEventListener("click", function (e) {
    var b = e.target.closest(".jump");
    if (b) { S.userScrolled = 0; seek(Number(b.getAttribute("data-t"))); }
  });

  /* ------------------------------------------------------------------ adapted notes (ClearNotes) & reading profile */
  $("ws-profile").onchange = function () {
    var val = $("ws-profile").value;
    SB.saveProfile({reading_profile: val}).then(function () {
      if (S.adapted) loadAdapted();
    });
  };
  function setAdapted(on) {
    S.adapted = on;
    $("t-adapted").setAttribute("aria-pressed", String(on));
    $("notes").hidden = on; $("legend").hidden = on;
    $("adapted").hidden = !on;
    if (on) loadAdapted();
  }
  function loadAdapted() {
    var rid = $("mat").value;
    $("ad-retry").hidden = true;
    if (!rid) { $("ad-msg").textContent = "Δεν υπάρχει αρχείο σημειώσεων για προσαρμογή."; return; }
    var profile = (SB.profile && SB.profile.reading_profile) || $("ws-profile").value || "clean";
    var key = rid + "/" + profile;
    $("ad-frame").hidden = true;
    $("ad-msg").textContent = "Το ClearNotes ετοιμάζει τις σημειώσεις σου…";
    var job = S.jobs[key];
    var start = job ? Promise.resolve(job) : (function () {
      var fd = new FormData(); fd.append("profile", profile);
      return fetch("/api/library/resources/" + encodeURIComponent(rid) + "/open", {method: "POST", body: fd})
        .then(function (r) { if (!r.ok) throw new Error("Δεν ξεκίνησε η προσαρμογή. Έλεγξε ότι το StudentBridge τρέχει."); return r.json(); })
        .then(function (j) { S.jobs[key] = j.id; return j.id; });
    })();
    var pollCount = 0;
    start.then(function poll(id) {
      pollCount++;
      return fetch("/api/jobs/" + id).then(function (r) { if (!r.ok) throw new Error("Δεν βρέθηκε η εργασία προσαρμογής."); return r.json(); }).then(function (j) {
        if (j.state === "done") {
          $("ad-msg").textContent = "Προσαρμοσμένη προβολή · το πρωτότυπο παραμένει διαθέσιμο.";
          $("ad-frame").src = "/api/jobs/" + id + "/view";
          $("ad-frame").hidden = false;
          return;
        }
        if (j.state === "error" || j.state === "cancelled") throw new Error(j.error || "Η προσαρμογή σταμάτησε. Το πρωτότυπο κείμενο παραμένει διαθέσιμο.");
        if (pollCount > 180) throw new Error("Η προσαρμογή καθυστερεί πολύ. Δοκίμασε ξανά ή συνέχισε με το πρωτότυπο.");
        if (j.label) $("ad-msg").textContent = j.label + (j.total ? " (" + j.done + "/" + j.total + ")" : "");
        return new Promise(function (r) { setTimeout(r, 700); }).then(function () { return poll(id); });
      });
    }).catch(function (e) {
      $("ad-msg").textContent = e.message;
      $("ad-retry").hidden = false;
      delete S.jobs[key];
    });
  }
  $("mat").onchange = function () {
    if (S.adapted) { loadAdapted(); return; }
    var target = $("mat-" + $("mat").value);
    if (target) {
      var det = target.closest && target.closest("details");
      if (det && !det.open) det.open = true;
      S.userScrolled = Date.now();
      target.scrollIntoView({behavior: reduced.matches ? "auto" : "smooth", block: "start"});
    }
  };
  function syncAdaptedTheme() {
    try {
      var fr = $("ad-frame");
      if (!fr || !fr.contentDocument || !fr.contentDocument.documentElement) return;
      fr.contentDocument.documentElement.setAttribute("data-theme", document.documentElement.getAttribute("data-theme") || "light");
    } catch (e) {}
  }
  if ($("ad-frame")) $("ad-frame").addEventListener("load", syncAdaptedTheme);
  if (typeof MutationObserver !== "undefined") {
    new MutationObserver(syncAdaptedTheme).observe(document.documentElement, {attributes: true, attributeFilter: ["data-theme"]});
  }

  $("t-adapted").onclick = function () { setAdapted(!S.adapted); };
  $("ad-orig").onclick = function () { setAdapted(false); };
  $("ad-retry").onclick = loadAdapted;

  /* ------------------------------------------------------------------ signer (SignBridge /embed) */
  function signSay(id, text) {
    if (S.sign && S.signReady) S.signer.contentWindow.postMessage({type: "sb.sign", id: id, text: text}, S.signOrigin);
  }
  function signStop() {
    if (S.signReady) S.signer.contentWindow.postMessage({type: "sb.stop"}, S.signOrigin);
    $("signnote").textContent = "";
  }
  function signSettings() {
    if (!S.signReady || !SB.profile) return;
    var msg = {type: "sb.settings", speed: SB.profile.sign.speed, captions: true};
    if (SB.profile.sign.avatar) msg.avatar = SB.profile.sign.avatar;   // the character chosen in Settings › SignFlow
    S.signer.contentWindow.postMessage(msg, S.signOrigin);
  }
  var signerReconnector = createSignerReconnector({
    checkSign: function () { return SB.checkSign ? SB.checkSign() : fetch("/api/sign/status").then(function (r) { return r.json(); }); },
    intervalMs: 5000,
    onAvailable: function (st) {
      if (!S.sign) return;
      mountSignerWithStatus(st);
    },
  });

  function showSignerOffline() {
    S.signer = null;
    S.signReady = false;
    var hon = document.querySelector("#signpane .signer-honesty");
    if (hon) hon.hidden = false;
    $("signer").innerHTML = '<div class="off" role="status"><p><strong>Η νοηματική δεν είναι διαθέσιμη τώρα.</strong></p>' +
      '<p class="muted">Η τοπική υπηρεσία SignFlow επανεκκινείται ή δεν τρέχει. Ελέγχουμε αυτόματα κάθε 5 δευτερόλεπτα — μπορείς να συνεχίσεις κανονικά με το βίντεο και τις σημειώσεις.</p>' +
      '<div><button type="button" class="small-btn" id="sign-retry">Νέος έλεγχος</button></div></div>';
    var rb = $("sign-retry");
    if (rb) rb.onclick = function () { mountSigner(true); };
    if (S.sign) signerReconnector.start();
  }

  function mountSignerWithStatus(st) {
    if (!st || !st.available) {
      showSignerOffline();
      return;
    }
    signerReconnector.stop();
    S.signReady = false;
    S.signOrigin = new URL(st.embed).origin;
    var stage = document.createElement("div");
    stage.className = "signer-stage";
    S.signer = document.createElement("iframe");
    S.signer.src = st.embed + "?honesty=host";   // the platform shows the label once (badge); SPEC §3
    S.signer.title = "Χαρακτήρας Ελληνικής Νοηματικής Γλώσσας";
    S.signer.setAttribute("allow", "");
    stage.appendChild(S.signer);
    $("signer").replaceChildren(stage);
    var frame = S.signer;
    frame.addEventListener("load", function () {
      setTimeout(function () { if (!S.signReady && S.signer === frame) frame.contentWindow.postMessage({type: "sb.hello"}, S.signOrigin); }, 800);
      setTimeout(function () {
        if (!S.signReady && S.signer === frame && S.sign) {
          // Iframe failed to announce ready (e.g. SignBridge restarted mid-load): poll until it answers again
          signerReconnector.start();
        }
      }, 4500);
    });
  }

  window.addEventListener("message", function (e) {
    if (!S.signer || e.source !== S.signer.contentWindow || e.origin !== S.signOrigin) return;
    var m = e.data || {};
    if (m.type === "sb.ready") {
      S.signReady = true;
      signerReconnector.stop();
      var hon = document.querySelector("#signpane .signer-honesty");
      if (hon) hon.hidden = true;   // embed renders its own permanent honesty footer; keep one label on screen
      signSettings();
    }
    else if (m.type === "caption" || m.type === "sb.caption" || m.type === "sb.done" || m.type === "sb.error") {
      var showSpelled = !!(SB.profile && SB.profile.sign && SB.profile.sign.show_spelled);
      var html = renderSignNote(m, showSpelled);
      if (m.type === "sb.done" || m.type === "sb.error" || html) {
        $("signnote").innerHTML = html;
      }
      if (m.type === "sb.error" && S.sign) {
        // Check if SignBridge went down and auto-reconnect when back
        (SB.checkSign ? SB.checkSign() : Promise.resolve({available: false})).then(function (st) {
          if (!st || !st.available) showSignerOffline();
        });
      }
    }
  });
  function mountSigner(checkFresh) {
    var req = checkFresh && SB.checkSign ? SB.checkSign() : SB.sign;
    $("signer").innerHTML = '<div class="off"><p><strong>Έλεγχος υπηρεσίας νοηματικής…</strong></p></div>';
    req.then(mountSignerWithStatus).catch(showSignerOffline);
  }
  function setNotes(on) {
    $("grid").classList.toggle("no-notes", !on);
    $("t-notes").setAttribute("aria-pressed", String(!!on));
  }
  $("t-notes").addEventListener("click", function () {
    setNotes($("t-notes").getAttribute("aria-pressed") !== "true");
  });
  function syncRightColumn() {
    // From what is really on screen: Ask can hide itself (e.g. a lecture with no slides) without a toggle, and the
    // signer then kept only 44 % of the column (seen on the Αυγερινός lecture).
    // Always a real true/false: classList.toggle(x, undefined) FLIPS the class instead of removing it (S.ask starts
    // undefined), which randomly halved the signer.
    var askShown = !!S.ask && !$("askpane").hidden;
    var hasRight = !!S.sign || askShown;
    $("ws-right").hidden = !hasRight;
    $("grid").classList.toggle("no-sign", !hasRight);
    $("ws-right").classList.toggle("both-open", !!S.sign && askShown);
  }
  if (window.MutationObserver) {
    new MutationObserver(function () { syncRightColumn(); }).observe($("askpane"), {attributes: true, attributeFilter: ["hidden"]});
  }
  function setSign(on, persist) {
    S.sign = on;
    $("t-sign").setAttribute("aria-pressed", String(on));
    $("signpane").hidden = !on;
    syncRightColumn();
    if (persist) SB.saveProfile({sign: {enabled: on}});
    if (!on) { signerReconnector.stop(); signStop(); return; }
    if (S.signer) return;
    mountSigner(false);
  }
  $("t-sign").onclick = function () { setSign(!S.sign, true); };

  if (SB.mountAsk) {
    SB.mountAsk({
      lessonId: lessonId,
      pane: $("askpane"),
      toggleBtn: $("t-ask"),
      onToggle: function (on) {
        S.ask = on;
        syncRightColumn();
      },
      onJumpCue: function (sec) {
        S.userScrolled = 0;
        seek(sec);
      },
      onJumpBlock: function (blockId) {
        if (S.adapted) setAdapted(false);
        var el = $("blk-" + blockId);
        if (!el) return;
        var det = el.closest && el.closest("details");
        if (det && !det.open) det.open = true;
        S.userScrolled = Date.now();
        el.scrollIntoView({behavior: reduced.matches ? "auto" : "smooth", block: "center"});
        el.classList.add("is-cited");
        setTimeout(function () { el.classList.remove("is-cited"); }, 2600);
      },
    });
  }

  /* ------------------------------------------------------------------ commands (keyboard, FacePilot) */
  window.addEventListener("sb:command", function (e) {
    var a = e.detail && e.detail.action;
    var notesBox = $("notes-box");
    var scrollStep = Math.round((notesBox ? notesBox.clientHeight : 400) * 0.55);
    var map = {
      "play-pause": function () { S.playing ? pause() : play(); return true; },
      "toggle-sign": function () { setSign(!S.sign, true); return true; },
      "toggle-adapted": function () { setAdapted(!S.adapted); return true; },
      "next": function () {
        if (!S.cues.length) return false;
        var c = S.cues[Math.max(0, S.cue) + 1];
        if (c) seek(c.start);
        return true;
      },
      "prev": function () {
        if (!S.cues.length) return false;
        var c = S.cues[Math.max(0, S.cue - 1)];
        if (c) seek(c.start);
        return true;
      },
      "scroll-down": function () {
        if (!notesBox) return false;
        S.userScrolled = Date.now();
        notesBox.scrollBy({top: scrollStep, behavior: reduced.matches ? "auto" : "smooth"});
        return true;
      },
      "scroll-up": function () {
        if (!notesBox) return false;
        S.userScrolled = Date.now();
        notesBox.scrollBy({top: -scrollStep, behavior: reduced.matches ? "auto" : "smooth"});
        return true;
      },
    };
    if (map[a] && map[a]()) e.preventDefault();
  });
  window.addEventListener("sb:profile", function (e) {
    signSettings();
    if (e.detail && e.detail.reading_profile) $("ws-profile").value = e.detail.reading_profile;
  });

  /* ------------------------------------------------------------------ load */
  function loadLesson() {
    $("err-box").hidden = true;
    $("grid").hidden = false;
    Promise.all([fetch("/api/lessons/" + encodeURIComponent(lessonId) + "/content").then(function (r) {
      if (!r.ok) throw new Error(r.status === 404 ? "Αυτός ο χώρος μελέτης δεν υπάρχει πια. Επέστρεψε στα μαθήματά σου για να ανοίξεις ξανά τη διάλεξη."
        : "Δεν ήταν δυνατή η φόρτωση του χώρου μελέτης (σφάλμα " + r.status + "). Δοκίμασε ξανά.");
      return r.json();
    }), SB.ready]).then(function (res) {
      var c = res[0], p = res[1], l = c.lesson;
      S.loaded = true;
      if (p.reading_profile) $("ws-profile").value = p.reading_profile;
      try { localStorage.setItem("sb.lastLesson", lessonId); } catch (e) {}
      // «Γραμμική Άλγεβρα (K03) (μέρος 2)» is a file-style name: the part goes to the byline with the date.
      var shownTitle = String(l.title || "").replace(/\s*\(μέρος \d+\)\s*$/, "") || l.title;
      S.shownTitle = shownTitle;
      document.title = shownTitle + " · StudentBridge";
      $("title").textContent = shownTitle;
      $("course").textContent = l.course_title || "";
      var byBits = [];
      if (l.lecturers && l.lecturers.length) byBits.push(l.lecturers.join(", "));
      if (l.date) byBits.push(fmtLessonDate(l.date));
      if (l.part) byBits.push("μέρος " + l.part);
      if ($("ws-byline")) {
        $("ws-byline").textContent = byBits.join(" · ");
        $("ws-byline").hidden = !byBits.length;
      }
      if (!l.course_title && l.course_id) {
        fetch("/api/library/courses/" + encodeURIComponent(l.course_id)).then(function (r) { return r.json(); })
          .then(function (co) { $("course").textContent = co.title || ""; }).catch(function () {});
      }
      S.cues = c.cues; S.blocks = c.blocks; S.align = c.alignment;
      S.duration = S.cues.length ? S.cues[S.cues.length - 1].end : 0;
      $("seek").max = S.duration || 1;
      S.page = l.video.url || "";
      S.kind = l.video.kind;
      S.lessonSeconds = l.seconds || 0;
      if ($("clock-pick")) $("clock-pick").hidden = false;
      if ($("clock-p")) $("clock-p").textContent = "Η νοηματική και οι σημειώσεις ακολουθούν τον χρόνο της διάλεξης.";

      if (l.video.kind === "uniflix") {
        var credit = '<a href="' + esc(l.video.url) + '" target="_blank" rel="noopener">Uniflix ΕΚΠΑ</a> · CC BY-NC-ND' +
          (l.lecturers && l.lecturers.length ? " · " + esc(l.lecturers.join(", ")) : "");
        var hls = /\.m3u8(\?|$)/.test(l.video.src || "");
        if (l.video.src && (!hls || document.createElement("video").canPlayType("application/vnd.apple.mpegurl"))) useVideo(l.video.src, credit, {resumeAt: startFromHash(location.hash)});
        else {
          $("vid-src").innerHTML = credit;
          if ($("clock")) $("clock").hidden = true;
          showVideoPlaceholder("offline");
        }
        if (!c.cues.length) { captionsPanel({state: "none"}); pollCaptions(); }
        autoNote(l);
      } else if (l.video.kind === "delos" || l.video.kind === "url") {
        $("vid-src").innerHTML = '<a href="' + esc(l.video.url) + '" target="_blank" rel="noopener">Βίντεο στην πηγή</a>';
        if ($("clock")) $("clock").hidden = true;
        showVideoPlaceholder("external");
      }
      drawCues();
      drawNotes(c.materials);
      var at = 0;
      try { at = Number(localStorage.getItem("sb.pos." + lessonId)) || 0; } catch (e) {}
      if (at > 0 && at < S.duration) seek(at); else tick();
      setSign(!!(p.sign && p.sign.enabled), false);
    }).catch(function (e) {
      $("course").textContent = "Μη διαθέσιμο";
      $("err").textContent = e.message;
      $("err-box").hidden = false;
      $("grid").hidden = true;
    });
  }
  $("err-retry").onclick = loadLesson;
  loadLesson();
})();
