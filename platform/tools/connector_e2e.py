"""End-to-end test: the real extension in a real Chrome, against the mock eClass/Delos and a real StudentBridge server.

    python tools/connector_e2e.py [--chrome PATH] [--shots DIR]

Needs: playwright (pip), a Chrome that can load unpacked extensions (Chrome for Testing or Chromium; branded Chrome
137+ cannot). What it proves: login wall respected, only enrolled courses, hidden files skipped, lecturer-blocked
PDFs kept as links only, unsupported types not imported, files imported with course/section/origin, changes
detected on reconnect, expired session stops cleanly, Delos lecture + captions, and the API refusing the extension
where it must.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import mock_eclass  # noqa: E402

BACKEND = "http://127.0.0.1:8100"
ECLASS = "http://eclass.localhost:8300"
DELOS = "http://delos.localhost:8301"


def http(method, url, body=None, headers=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def wait_port(port, t=20):
    end = time.time() + t
    while time.time() < end:
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.2)
    raise SystemExit(f"port {port} did not open")


class Check:
    def __init__(self):
        self.ok, self.bad = 0, []

    def __call__(self, cond, what):
        print(("  PASS " if cond else "  FAIL ") + what)
        if cond:
            self.ok += 1
        else:
            self.bad.append(what)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chrome", default=shutil.which("google-chrome") or shutil.which("chromium") or "")
    ap.add_argument("--shots", default="")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright

    tmp = Path(tempfile.mkdtemp(prefix="sb_e2e_"))
    for app, port in ((mock_eclass.eclass_app(), 8300), (mock_eclass.delos_app(), 8301)):
        threading.Thread(target=mock_eclass.serve, args=(app, port), daemon=True).start()
    env = dict(os.environ, UNIBRIDGE_DATA_DIR=str(tmp / "data"), UNIBRIDGE_LLM="off", UNIBRIDGE_PORT="8100")
    srv = subprocess.Popen([sys.executable, str(ROOT / "server" / "app.py")], env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for p in (8100, 8300, 8301):
        wait_port(p)

    ext = tmp / "ext"
    shutil.copytree(ROOT / "extension", ext)
    man = json.loads((ext / "manifest.json").read_text(encoding="utf-8"))
    man["host_permissions"] += [ECLASS + "/*", DELOS + "/*"]
    (ext / "manifest.json").write_text(json.dumps(man), encoding="utf-8")
    shots = Path(a.shots) if a.shots else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    check = Check()

    try:
        with sync_playwright() as pw:
            ctx = pw.chromium.launch_persistent_context(
                str(tmp / "profile"), executable_path=a.chrome or None, headless=False,
                args=["--headless=new", f"--disable-extensions-except={ext}", f"--load-extension={ext}"],
                viewport={"width": 440, "height": 720})
            sw = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker", timeout=15000)
            ext_id = sw.url.split("/")[2]

            print("1. Student logs in to eClass normally (mock login stands in for CAS)")
            ec = ctx.new_page()
            ec.goto(ECLASS + "/main/portfolio.php")
            check("login_form" in ec.url, "eClass sends a logged-out student to the login page")
            ec.fill("input[name=u]", "student")
            ec.fill("input[name=p]", "not-a-real-password")
            ec.click("button")
            ec.wait_for_url("**/portfolio.php")

            pop = ctx.new_page()
            pop.goto(f"chrome-extension://{ext_id}/popup.html")
            tab_of = lambda pattern: pop.evaluate(
                "p => new Promise(r => chrome.tabs.query({url: p}, t => r(t[0].id)))", pattern)
            ec_tab = tab_of(ECLASS + "/*")

            print("2. Pairing with StudentBridge")
            st, body = http("POST", BACKEND + "/api/connect/code")
            check(st == 200 and len(body.get("code", "")) == 8, "StudentBridge shows a one-time pairing code")
            pop.goto(f"chrome-extension://{ext_id}/popup.html?tab={ec_tab}")
            pop.fill("#code", "WRONG123")
            pop.click("#pair")
            pop.wait_for_selector(".error")
            check("Λάθος" in pop.inner_text("#msg"), "a wrong code is refused")
            pop.fill("#code", body["code"])
            pop.click("#pair")
            pop.wait_for_selector("#discover")
            check(True, "paired with the real code")
            st2, _ = http("POST", BACKEND + "/api/connect/pair", {"code": body["code"]})
            check(st2 == 400, "the same code cannot be used twice")

            print("3. Discover courses")
            pop.click("#discover")
            pop.wait_for_selector("#scan")
            txt = pop.inner_text("main")
            check("Θεωρία Γράφων" in txt and "Διακριτά Μαθηματικά" in txt, "finds the enrolled courses")
            check("ΔΕΝ είμαι εγγεγραμμένος" not in txt, "does not list a course the student is not enrolled in")
            if shots:
                pop.screenshot(path=str(shots / "1_courses.png"))
            pop.click("#all")
            pop.click("#scan")
            pop.wait_for_selector("#go", timeout=30000)
            txt = pop.inner_text("main")
            for name in ("Ύλη μαθήματος", "Διάλεξη 1: Βασικές έννοιες", "Σημειώσεις", "Απομαγνητοφώνηση",
                         "Πρόοδος 2025"):
                check(name in txt, f"found «{name}» (incl. inside sub-folders)")
            check("Πρόχειρο" not in txt, "skips a file the lecturer hid")
            check("Λύσεις ασκήσεων" in txt and "Μόνο σύνδεσμος" in txt, "a download-blocked PDF is offered as a link only")
            check("Δεν υποστηρίζεται" in txt, "a .zip is shown as not supported")
            check("Επιπλέον" in txt or "Διαλέξεις / Επιπλέον" in txt, "keeps the folder path as the section")
            if shots:
                pop.screenshot(path=str(shots / "2_scan.png"), full_page=True)
            zip_box = pop.locator("li", has_text="Κώδικας εργαστηρίου").locator("input")
            check(zip_box.is_disabled(), "the unsupported file cannot be ticked")

            print("4. Import")
            pop.click("#go")
            pop.wait_for_selector("#again", timeout=60000)
            txt = " ".join(pop.inner_text("main").split())
            check("Νέα αρχεία: 5" in txt, "5 files imported")
            check("Σύνδεσμοι: 2" in txt, "2 links kept (blocked PDF, external)")
            if shots:
                pop.screenshot(path=str(shots / "3_done.png"))
            st, lib = http("GET", BACKEND + "/api/library")
            courses = {c["external_id"]: c for c in lib["courses"]}
            check(set(courses) == {"DI123", "DI456"}, "StudentBridge now has exactly the 2 courses")
            check(all(c["source"] == "eclass_browser" and c["institution"] == "eclass.localhost:8300"
                      for c in courses.values()), "each course records where it came from")
            st, c1 = http("GET", BACKEND + f"/api/library/courses/{courses['DI123']['id']}")
            items = {i["title"]: i for i in c1["items"]}
            check(items["Ύλη μαθήματος"]["kind"] == "file" and items["Ύλη μαθήματος"]["sha256"], "file stored with hash")
            check(items["Απομαγνητοφώνηση"]["section"] == "Διαλέξεις / Επιπλέον", "section path recorded")
            check(items["Λύσεις ασκήσεων"]["kind"] == "restricted" and not items["Λύσεις ασκήσεων"]["sha256"],
                  "blocked PDF is NOT downloaded, only linked")
            check(items["Ύλη μαθήματος"]["source_url"].startswith(ECLASS + "/modules/document/file.php/DI123/"),
                  "original eClass link kept")
            check(items["Διάλεξη 1: Βασικές έννοιες"]["filename"] == "dialeksi1.pptx", "original filename kept")

            print("5. Reconnect after the lecturer changed a file")
            urllib.request.urlopen("http://127.0.0.1:8300/__bump").read()
            pop.click("#again")
            pop.click("#discover")
            pop.wait_for_selector("#scan")
            pop.click("#all")
            pop.click("#scan")
            pop.wait_for_selector("#go", timeout=30000)
            row = pop.locator("li", has_text="Ύλη μαθήματος")
            check("Άλλαξε" in row.inner_text(), "the changed file is marked «Άλλαξε»")
            check("Υπάρχει ήδη" in pop.locator("li", has_text="Πρόοδος 2025").inner_text(),
                  "unchanged files are marked «Υπάρχει ήδη» and left unticked")
            check(pop.locator("input[type=checkbox]:checked").count() == 1, "only the changed file is pre-selected")
            pop.click("#go")
            pop.wait_for_selector("#again", timeout=60000)
            check("Ενημερωμένα: 1" in " ".join(pop.inner_text("main").split()), "the new version replaced the old one")
            st, c1 = http("GET", BACKEND + f"/api/library/courses/{courses['DI123']['id']}")
            syl = next(i for i in c1["items"] if i["title"] == "Ύλη μαθήματος")
            check(syl["versions"] == 2, "version count went up")

            print("6. eClass session expires during a scan")
            pop.click("#again")
            pop.click("#discover")
            pop.wait_for_selector("#scan")
            urllib.request.urlopen("http://127.0.0.1:8300/__expire").read()
            pop.click("#all")
            pop.click("#scan")
            pop.wait_for_selector(".error", timeout=30000)
            check("έληξε" in pop.inner_text("main"), "stops and asks the student to log in again")

            print("7. Delos lecture")
            dl = ctx.new_page()
            dl.goto(DELOS + "/lecture/42")
            dl_tab = tab_of(DELOS + "/*")
            pop.goto(f"chrome-extension://{ext_id}/popup.html?tab={dl_tab}")
            pop.wait_for_selector("#delos")
            pop.click("#delos")
            pop.wait_for_selector("#open")
            check("υπότιτλους" in pop.inner_text("main"), "lecture added with its captions")
            st, lib = http("GET", BACKEND + "/api/library")
            d = next(c for c in lib["courses"] if c["source"] == "delos_browser")
            check(d["title"] == "Θεωρία Γράφων", "the course name was read from the page")
            st, dc = http("GET", BACKEND + f"/api/library/courses/{d['id']}")
            kinds = sorted(i["kind"] for i in dc["items"])
            check(kinds == ["file", "video"], "video kept as a link, captions stored as a file")

            print("8. What the server refuses")
            origin = {"Origin": f"chrome-extension://{ext_id}"}
            check(http("GET", BACKEND + "/api/library", headers=origin)[0] == 403,
                  "the extension cannot read the student's library")
            check(http("POST", BACKEND + "/api/connect/eclass/status", {"institution": "x", "courses": []},
                       headers=origin)[0] == 401, "connector calls without the pairing token are refused")
            check(http("POST", BACKEND + "/api/connect/code", headers={"Origin": "https://evil.example"})[0] == 403,
                  "another website cannot create pairing codes")
            perms = man["permissions"]
            check("cookies" not in perms and "webRequest" not in perms, "extension has no cookie/traffic permissions")
            if shots:
                lp = ctx.new_page()
                lp.set_viewport_size({"width": 1200, "height": 800})
                lp.goto(BACKEND + "/library")
                lp.wait_for_timeout(800)
                lp.screenshot(path=str(shots / "4_library.png"), full_page=True)
                lp.click("text=Θεωρία Γράφων >> nth=0")
                lp.wait_for_selector(".items")
                lp.screenshot(path=str(shots / "5_course.png"), full_page=True)
            ctx.close()
    finally:
        srv.terminate()
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"\n{check.ok} passed, {len(check.bad)} failed")
    for b in check.bad:
        print("  FAILED:", b)
    sys.exit(1 if check.bad else 0)


if __name__ == "__main__":
    main()
