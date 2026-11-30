"""A small fake Open eClass + Delos, for testing the StudentBridge Connector without a real university account.

The HTML copies the structure of the real Open eClass 4.x templates (gunet/openeclass: main/portfolio_functions.php,
resources/views/modules/document/index.blade.php): course links `courses/CODE/`, the documents table with folders
(`openDir=`), files (`file.php/CODE/...`), lecturer-blocked PDFs (`main/prevent_pdf.php?urlPr=`), hidden rows
(`tr.not_visible`), external links (`ext.php`). Login is a FAKE form that stands in for NKUA's CAS - it only sets
a cookie. Nothing here talks to a real university.

    python tools/mock_eclass.py            -> eClass on http://eclass.localhost:8300, Delos on http://delos.localhost:8301
"""
from __future__ import annotations

import io
import secrets
import sys
import threading
import time
from html import escape
from pathlib import Path
from urllib.parse import quote

import uvicorn
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "samples"
SESSIONS: set[str] = set()


def pdf_bytes(text: str) -> bytes:
    body = f"BT /F1 18 Tf 72 720 Td ({text}) Tj ET".encode()
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            b"<< /Length %d >>\nstream\n" % len(body) + body + b"\nendstream",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, offs = io.BytesIO(), []
    out.write(b"%PDF-1.4\n")
    for i, o in enumerate(objs, 1):
        offs.append(out.tell())
        out.write(b"%d 0 obj\n" % i + o + b"\nendobj\n")
    x = out.tell()
    out.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1))
    for o in offs:
        out.write(b"%010d 00000 n \n" % o)
    out.write(b"trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x))
    return out.getvalue()


def sample(name: str) -> bytes:
    p = SAMPLES / name
    return p.read_bytes() if p.exists() else pdf_bytes(name)


# course code -> {title, enrolled, tree: {dir: [entries]}}; entry = (kind, name, title, extra)
COURSES = {
    "DI123": {"title": "Θεωρία Γράφων", "enrolled": True, "tree": {
        "": [("dir", "/Dialekseis", "Διαλέξεις", None),
             ("file", "/syllabus.pdf", "Ύλη μαθήματος", "pdf"),
             ("prevent", "/lysis_askiseon.pdf", "Λύσεις ασκήσεων", "pdf"),
             ("hidden", "/draft.pdf", "Πρόχειρο (κρυφό)", "pdf"),
             ("ext", "/link1", "Βιβλίο στο Eudoxus", "https://eudoxus.gr"),
             ("file", "/code.zip", "Κώδικας εργαστηρίου", "zip")],
        "/Dialekseis": [("file", "/Dialekseis/dialeksi1.pptx", "Διάλεξη 1: Βασικές έννοιες", "pptx"),
                        ("file", "/Dialekseis/simeioseis.docx", "Σημειώσεις", "docx"),
                        ("dir", "/Dialekseis/Extra", "Επιπλέον", None)],
        "/Dialekseis/Extra": [("file", "/Dialekseis/Extra/apomagnitofonisi.vtt", "Απομαγνητοφώνηση", "vtt")]}},
    "DI456": {"title": "Διακριτά Μαθηματικά", "enrolled": True, "tree": {
        "": [("file", "/proodos_2025.pdf", "Πρόοδος 2025", "pdf")]}},
    "XX999": {"title": "Μάθημα όπου ΔΕΝ είμαι εγγεγραμμένος", "enrolled": False, "tree": {
        "": [("file", "/secret.pdf", "Δεν πρέπει να φανεί", "pdf")]}},
}
VERSION = {"n": 1}


def content_for(code: str, path: str) -> bytes:
    name = path.rsplit("/", 1)[-1]
    if name.endswith(".pptx"):
        return sample("διάλεξη_γράφοι.pptx")
    if name.endswith(".docx"):
        return sample("σημειώσεις_γράφοι.docx")
    if name.endswith(".vtt"):
        return sample("διάλεξη.vtt")
    if name.endswith(".zip"):
        return b"PK\x03\x04fakezip"
    return pdf_bytes(f"{code} {name} v{VERSION['n'] if name == 'syllabus.pdf' else 1}")


def page(title: str, body: str) -> HTMLResponse:
    return HTMLResponse(f"""<!doctype html><html lang="el"><head><meta charset="utf-8"><title>{escape(title)}</title></head>
<body><nav><a href="/">eClass</a> · <a href="/main/portfolio.php">Χαρτοφυλάκιο</a>
 · <a href="/modules/auth/listfaculte.php">Κατάλογος μαθημάτων</a></nav><main>{body}</main></body></html>""")


def authed(req: Request) -> bool:
    return req.cookies.get("PHPSESSID") in SESSIONS


def eclass_app() -> FastAPI:
    app = FastAPI()

    @app.get("/")
    def home(req: Request):
        if authed(req):
            return RedirectResponse("/main/portfolio.php")
        return page("eClass", "<a href='/main/login_form.php'>Σύνδεση</a>")

    @app.get("/main/login_form.php")
    def login_form():
        return page("Σύνδεση", """<p>ΨΕΥΤΙΚΗ σύνδεση για δοκιμές (στη θέση του CAS).</p>
<form method="post"><input name="u"><input type="password" name="p"><button>Σύνδεση</button></form>""")

    @app.post("/main/login_form.php")
    def login(u: str = Form(""), p: str = Form("")):
        sid = secrets.token_hex(8)
        SESSIONS.add(sid)
        r = RedirectResponse("/main/portfolio.php", status_code=303)
        r.set_cookie("PHPSESSID", sid, httponly=True, samesite="lax")
        return r

    @app.get("/main/portfolio.php")
    def portfolio(req: Request):
        if not authed(req):
            return RedirectResponse("/main/login_form.php")
        cards = "".join(f"""<div class='card'><div class='card-body'>
<a class='TextBold' href='https://ignored.invalid/x'></a><a class='TextBold' href='/courses/{c}/'>{escape(v['title'])}</a>
<span class='small-text'>{c}</span></div></div>""" for c, v in COURSES.items() if v["enrolled"])
        return page("Χαρτοφυλάκιο", f"<h1>Τα μαθήματά μου</h1>{cards}")

    @app.get("/courses/{code}/")
    def course_home(code: str, req: Request):
        if not authed(req):
            return RedirectResponse("/main/login_form.php")
        c = COURSES.get(code)
        if not c or not c["enrolled"]:
            return RedirectResponse("/main/portfolio.php")
        return page(c["title"], f"<h1>{escape(c['title'])}</h1><a href='/modules/document/index.php?course={code}'>Έγγραφα</a>")

    @app.get("/modules/document/index.php")
    def documents(req: Request, course: str, openDir: str = "", sort: str = ""):
        if not authed(req):
            return RedirectResponse("/main/login_form.php")
        c = COURSES.get(course)
        if not c or not c["enrolled"]:
            return RedirectResponse("/main/portfolio.php")
        base = f"/modules/document/index.php?course={course}&amp;"
        rows = []
        for kind, path, title, extra in c["tree"].get(openDir, []):
            url = f"/modules/document/file.php/{course}{quote(path)}"
            cls = "not_visible" if kind == "hidden" else "visible"
            if kind == "dir":
                link = f"<a class='fileURL-link' href='{base}openDir={quote(path)}'>{escape(title)}</a>"
                size, date = "", "01/10/2026"
            elif kind == "prevent":
                link = (f"<a class='fileURL-link' href='/main/prevent_pdf.php?urlPr={quote(url, safe='')}' "
                        f"target='_blank'>{escape(title)}</a><i class='fa-shield'></i>")
                size, date = "120 KB", "02/10/2026"
            elif kind == "ext":
                link = f"<a href='/modules/document/ext.php?course={course}&amp;path={quote(path)}'>{escape(title)}</a>"
                size, date = "", "03/10/2026"
            else:
                link = f"<a class='fileURL-link' href='{url}' title='{escape(title)}'>{escape(title)}</a>"
                size = f"{len(content_for(course, path)) / 1024:.1f} KB"
                date = f"0{VERSION['n']}/11/2026" if path == "/syllabus.pdf" else "04/10/2026"
            if kind == "hidden" and True:      # a student never sees hidden rows; keep one to test the guard anyway
                pass
            rows.append(f"""<tr class='{cls}'><td class='text-center checkbox_td d-none'></td>
<td class='fileURL-th'><input type='hidden' value='{base}download=x'><div class='d-flex'>{link}</div></td>
<td>{size}</td><td>{date}</td><td><a href='{base}openDir={quote(openDir)}&amp;delete=1'>⋯</a></td></tr>""")
        crumbs = f"<a href='{base}openDir=/'>Αρχικός</a>"
        head = (f"<thead><tr><th><a href='{base}openDir={quote(openDir)}&amp;sort=name'>Όνομα</a></th>"
                "<th>Μέγεθος</th><th>Ημερομηνία</th><th></th></tr></thead>")
        return page("Έγγραφα", f"<nav class='breadcrumb'>{crumbs}</nav><table class='table-default'>{head}"
                                f"<tbody>{''.join(rows)}</tbody></table>")

    @app.get("/modules/document/file.php/{code}/{path:path}")
    def file(code: str, path: str, req: Request):
        if not authed(req):
            return RedirectResponse("/main/login_form.php")
        c = COURSES.get(code)
        if not c or not c["enrolled"]:
            return Response("forbidden", 403)
        return Response(content_for(code, "/" + path), media_type="application/octet-stream")

    @app.get("/__expire")
    def expire():
        SESSIONS.clear()
        return {"ok": True}

    @app.get("/__bump")
    def bump():
        VERSION["n"] += 1
        return {"version": VERSION["n"]}

    return app


def delos_app() -> FastAPI:
    app = FastAPI()
    vtt = "WEBVTT\n\n00:00:01.000 --> 00:00:04.000\nΚαλημέρα σε όλους.\n\n00:00:04.000 --> 00:00:08.000\nΣήμερα μιλάμε για γράφους.\n"

    @app.get("/lecture/42")
    def lecture():
        return HTMLResponse("""<!doctype html><html lang="el"><head><meta charset="utf-8"><title>Delos</title>
<meta property="og:title" content="Θεωρία Γράφων - Διάλεξη 3"></head><body>
<nav class="breadcrumb"><a href="/">Delos</a> <a href="/course/DI123">Θεωρία Γράφων</a> <a href="#">Διάλεξη 3</a></nav>
<h1>Διάλεξη 3</h1><video controls src="/media/42.mp4"><track kind="captions" srclang="el" src="/captions/42.vtt"></video>
</body></html>""")

    @app.get("/captions/42.vtt")
    def captions():
        return Response(vtt, media_type="text/vtt")

    return app


def serve(app, port):
    uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")).run()


if __name__ == "__main__":
    threading.Thread(target=serve, args=(delos_app(), 8301), daemon=True).start()
    print("Mock eClass: http://eclass.localhost:8300   Mock Delos: http://delos.localhost:8301/lecture/42")
    serve(eclass_app(), 8300)
