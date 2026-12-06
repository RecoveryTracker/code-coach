"""Bramble Books: a deliberately vulnerable little web shop for the Web Lab.

Every bug here is on purpose - each one is a Web Lab challenge (challenges.py) and hides a flag. It is a practice
target in the spirit of Hacker101's CTF: you break it with the browser's DevTools (view source, the Network tab,
cookies, editing requests) or a few lines of Python.

Safety, by construction:
- It listens on 127.0.0.1 only (`serve` refuses any other host), on its own port, so it is a different ORIGIN from
  Code Coach: script you inject here cannot read the app's pages or storage.
- Its database is SQLite in MEMORY, made fresh at start; its "files" are a dict (VFS); nothing on the real disk is
  read or written, whatever the path says.
- Flags are HMAC(secret, challenge id) (flags.py); the secret comes from the environment (WEBLAB_SECRET).

Standard library only (http.server), so it starts anywhere the app runs. Run it with
`python -m code_coach.weblab.site` (port from WEBLAB_PORT, default 8780).
"""

from __future__ import annotations

import base64
import html
import json
import os
import posixpath
import re
import secrets as _secrets
import sqlite3
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from code_coach.weblab.flags import flag, proof_nonce

DEFAULT_PORT = 8780
LOOPBACK = {"127.0.0.1", "localhost", "::1"}

BOOKS = [
    # id, title, author, price in cents, category
    (1, "The Quiet Compiler", "R. Ashdown", 1899, "programming"),
    (2, "Gardens of Recursion", "L. Mbeki", 2450, "programming"),
    (3, "A Field Guide to Moths", "H. Okonkwo", 1599, "nature"),
    (4, "Bread, Slowly", "M. Duarte", 2100, "cooking"),
    (5, "The Lighthouse Ledger", "S. Varga", 1250, "fiction"),
    (6, "Small Engines of Night", "P. Lindqvist", 1375, "fiction"),
]


def _vfs(secret: str) -> dict[str, str]:
    """The download area's 'disk': a dict, never the real file system."""
    return {
        "/srv/bramble/files/catalog.txt": "Bramble Books catalogue, spring edition.\n"
        + "".join(f"{b[0]}. {b[1]} - {b[2]}\n" for b in BOOKS),
        "/srv/bramble/files/opening-hours.txt": "Mon-Sat 9:00-18:00. Closed Sundays.\n",
        "/srv/bramble/config/settings.ini": "[shop]\nname = Bramble Books\ncurrency = GBP\n",
        "/srv/bramble/config/secrets.txt": f"# never serve this file\nbackup_key = {flag(secret, 'path-traversal')}\n",
    }


class Lab:
    """One running lab: its database, reviews and secret. Shared by every request thread."""

    def __init__(self, secret: str):
        self.secret = secret
        self.lock = threading.Lock()
        self.admin_password = _secrets.token_urlsafe(18)
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.reset()

    def flag(self, cid: str) -> str:
        return flag(self.secret, cid)

    def reset(self) -> None:
        with self.lock:
            db = self.db
            db.executescript(
                """
                DROP TABLE IF EXISTS users; DROP TABLE IF EXISTS books; DROP TABLE IF EXISTS orders;
                DROP TABLE IF EXISTS staff_secrets; DROP TABLE IF EXISTS reviews;
                CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT);
                CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT, author TEXT, price INTEGER, category TEXT);
                CREATE TABLE orders (id INTEGER PRIMARY KEY, owner TEXT, item TEXT, total INTEGER, note TEXT);
                CREATE TABLE staff_secrets (id INTEGER PRIMARY KEY, label TEXT, value TEXT);
                CREATE TABLE reviews (id INTEGER PRIMARY KEY, book INTEGER, name TEXT, body TEXT);
                """
            )
            db.executemany("INSERT INTO users VALUES (?, ?, ?, ?)", [
                (1, "admin", self.admin_password, "admin"),
                (2, "guest", "guest", "customer"),
                (3, "m.okafor", _secrets.token_urlsafe(12), "customer"),
            ])
            db.executemany("INSERT INTO books VALUES (?, ?, ?, ?, ?)", BOOKS)
            db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", [
                (1001, "m.okafor", "Gardens of Recursion", 2450,
                 f"Gift wrap please. Door code {self.flag('idor')}"),
                (1042, "guest", "The Lighthouse Ledger", 1250, "Leave with the neighbour."),
            ])
            db.executemany("INSERT INTO staff_secrets VALUES (?, ?, ?)", [
                (1, "wifi", "bramble-guest-2026"),
                (2, "backup token", self.flag("sqli-union")),
            ])
            db.executemany("INSERT INTO reviews (book, name, body) VALUES (?, ?, ?)", [
                (1, "Ada", "Clear and calm. Loved chapter 3."),
                (5, "Teo", "Read it in one sitting."),
            ])
            db.commit()


# ── Page parts ──────────────────────────────────────────────────────────────

CSS = """
body{font-family:Georgia,serif;margin:0;background:#f6f1e7;color:#2b2a26}
header{background:#3d5a40;color:#f6f1e7;padding:14px 24px}
header a{color:#f6f1e7;margin-right:16px;text-decoration:none;font-family:system-ui,sans-serif;font-size:15px}
header strong{font-size:22px;margin-right:28px}
main{max-width:860px;margin:24px auto;padding:0 20px}
.card{background:#fff;border:1px solid #d8cfbd;border-radius:8px;padding:14px 18px;margin:12px 0}
.flag{font-family:ui-monospace,Consolas,monospace;background:#1e2a1f;color:#9df29d;padding:10px 14px;
border-radius:6px;display:inline-block;margin:8px 0}
input,select,textarea,button{font:inherit;padding:6px 8px;margin:4px 0}
.err{color:#9b1c1c;font-family:ui-monospace,Consolas,monospace;white-space:pre-wrap}
small{color:#6b6559}
"""


def _alert_hook(lab: Lab) -> str:
    """On every page: alert() is wrapped so a REAL injected alert can ask the server for the XSS flag.

    The proof request carries the page's address; the server only pays when that page really holds an injection
    (see `_xss_proof`). Running alert() from the console on a clean page earns nothing."""
    n = proof_nonce(lab.secret)
    return (
        "<script>(function(){var a=window.alert.bind(window);window.alert=function(m){"
        f"fetch('/__proof?n={n}&page='+encodeURIComponent(location.pathname+location.search))"
        ".then(function(r){return r.ok?r.text():''}).then(function(t){a(t?('XSS fired! '+t):String(m))})"
        ".catch(function(){a(String(m))})}})();</script>"
    )


def page(lab: Lab, title: str, body: str, *, user: dict | None = None, extra_head: str = "") -> str:
    who = (f"<a href='/account'>Signed in as {html.escape(user.get('user', '?'))}</a>"
           f"<a href='/logout?next=/'>Sign out</a>") if user else "<a href='/login'>Sign in</a>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)} - Bramble Books</title>
<style>{CSS}</style>{_alert_hook(lab)}{extra_head}</head>
<body><header><strong>Bramble Books</strong><a href="/">Home</a><a href="/books">Catalogue</a>
<a href="/search">Search</a><a href="/checkout">Checkout</a><a href="/download">Downloads</a>{who}</header>
<main>{body}</main></body></html>"""


APP_JS = """!function(){"use strict";var e={apiBase:"/api",build:"4.2.1-rc3",env:"production",\
maps:{provider:"tilecloud",key:"%(jskey)s"},features:{newCheckout:!0,staffCoupons:!1,reviewsV2:!1}},\
t=function(t){return fetch(e.apiBase+t,{credentials:"same-origin"}).then(function(e){return e.json()})};\
function n(){return t("/internal/coupons-v2?staff=1")}function r(){return t("/status")}\
function o(e){var t=document.getElementById("status");t&&(t.textContent=e.ok?"Shop open":"Shop closed")}\
r().then(o),e.features.staffCoupons&&n().then(function(e){console.log("staff coupons",e)}),\
window.__bramble={version:e.build}}();
"""


def _b64_session(data: dict) -> str:
    return base64.b64encode(json.dumps(data, separators=(",", ":")).encode()).decode()


def read_session(cookie_header: str | None) -> dict | None:
    """The `session` cookie: base64 of JSON - signed by nothing, which is the cookie-role bug."""
    if not cookie_header:
        return None
    for part in cookie_header.split(";"):
        name, _, value = part.strip().partition("=")
        if name == "session" and value:
            try:
                data = json.loads(base64.b64decode(value + "=" * (-len(value) % 4)).decode())
            except Exception:
                return None
            return data if isinstance(data, dict) else None
    return None


# ── The handler ─────────────────────────────────────────────────────────────

def make_handler(lab: Lab):
    class Handler(BaseHTTPRequestHandler):
        server_version = "BrambleHTTP/1.0"
        sys_version = ""

        def log_message(self, format, *args):  # noqa: A002 - quiet: the lab is not the app's log
            pass

        # replies
        def send(self, status: int, body: str, *, ctype="text/html; charset=utf-8", headers=()):
            data = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            for k, v in headers:
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)

        def html(self, title, body, status=200, headers=()):
            self.send(status, page(lab, title, body, user=self.user()), headers=headers)

        def redirect(self, where: str, headers=()):
            self.send_response(302)
            self.send_header("Location", where)
            self.send_header("Content-Length", "0")
            for k, v in headers:
                self.send_header(k, v)
            self.end_headers()

        def user(self) -> dict | None:
            return read_session(self.headers.get("Cookie"))

        def form(self) -> dict[str, str]:
            n = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(min(n, 100_000)).decode("utf-8", "replace") if n else ""
            if "json" in (self.headers.get("Content-Type") or ""):
                try:
                    data = json.loads(raw or "{}")
                    return {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}
                except json.JSONDecodeError:
                    return {}
            return {k: v[0] for k, v in parse_qs(raw, keep_blank_values=True).items()}

        # routing
        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            url = urlsplit(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query, keep_blank_values=True).items()}
            path = url.path
            routes = {
                "/": self.home, "/robots.txt": self.robots, "/staff-notes/": self.staff_notes,
                "/static/app.min.js": self.app_js, "/api/status": self.status,
                "/api/internal/coupons-v2": self.coupons, "/login": self.login_page, "/account": self.account,
                "/account/orders": self.order, "/admin": self.admin, "/checkout": self.checkout_page,
                "/search": self.search, "/books": self.books, "/download": self.download,
                "/logout": self.logout, "/__proof": self.xss_proof,
            }
            if path in routes:
                return routes[path](q)
            m = re.fullmatch(r"/book/(\d+)", path)
            if m:
                return self.book(int(m.group(1)), q)
            self.html("Not found", "<h1>Not found</h1><p>That page is not on the shelf.</p>", 404)

        def do_POST(self):
            path = urlsplit(self.path).path
            if path == "/login":
                return self.login(self.form())
            if path == "/checkout":
                return self.checkout(self.form())
            if path == "/reset":
                lab.reset()
                return self.send(200, "reset", ctype="text/plain")
            m = re.fullmatch(r"/book/(\d+)/review", path)
            if m:
                return self.review(int(m.group(1)), self.form())
            self.send(405, "Method not allowed", ctype="text/plain", headers=[("Allow", "GET")])

        # ── pages ──
        def home(self, q):
            body = f"""
<!-- TODO(dev): remove before launch. Staging check: {lab.flag('source-comment')} -->
<h1>Welcome to Bramble Books</h1>
<p>An independent bookshop since 1987. <span id="status">Checking the shop…</span></p>
<div class="card"><h3>This month</h3><p><a href="/book/1">The Quiet Compiler</a> and
<a href="/book/5">The Lighthouse Ledger</a> are 10% off.</p></div>
<div class="card"><small>Demo account for reviewers: <b>guest</b> / <b>guest</b></small></div>
<script src="/static/app.min.js"></script>"""
            self.html("Home", body)

        def robots(self, q):
            self.send(200, "User-agent: *\nDisallow: /staff-notes/\nDisallow: /admin\n", ctype="text/plain")

        def staff_notes(self, q):
            self.html("Staff notes", f"""<h1>Staff notes</h1><div class="card"><p>Reminder: the till float is in the
blue tin. Rota for next week is on the fridge.</p><p>Internal ref: <span class="flag">{lab.flag('robots')}</span></p>
</div>""")

        def app_js(self, q):
            self.send(200, APP_JS % {"jskey": lab.flag("js-secret")}, ctype="application/javascript")

        def status(self, q):
            self.send(200, json.dumps({"ok": True, "open": True}), ctype="application/json",
                      headers=[("X-Debug-Trace", lab.flag("response-header"))])

        def coupons(self, q):
            self.send(200, json.dumps({"coupons": [{"code": "STAFF-40", "off": "40%",
                                                    "note": lab.flag("js-endpoint")}]}),
                      ctype="application/json")

        def login_page(self, q, message: str = ""):
            msg = f"<p class='err'>{message}</p>" if message else ""
            self.html("Sign in", f"""<h1>Sign in</h1>{msg}<form method="post" action="/login" class="card">
<label>Username<br><input name="username" autocomplete="username"></label><br>
<label>Password<br><input name="password" type="password" autocomplete="current-password"></label><br>
<button>Sign in</button></form><small>Demo account: guest / guest</small>""")

        def login(self, f):
            username, password = f.get("username", ""), f.get("password", "")
            # THE BUG (sqli-login): the input is pasted into the SQL text.
            sql = f"SELECT username, role, password FROM users WHERE username = '{username}' AND password = '{password}'"
            try:
                with lab.lock:
                    row = lab.db.execute(sql).fetchone()
            except sqlite3.Error as e:
                return self.login_page({}, f"Database error: {html.escape(str(e))}\nQuery: {html.escape(sql)}")
            if not row:
                return self.login_page({}, "Wrong username or password.")
            name, role, real_password = row
            cookie = _b64_session({"user": name, "role": role})
            extra = ""
            if name == "admin" and password != real_password:
                extra = (f"<p>You are signed in as admin without knowing the password.</p>"
                         f"<span class='flag'>{lab.flag('sqli-login')}</span>")
            self.send(200, page(lab, "Signed in", f"<h1>Welcome back, {html.escape(name)}</h1>{extra}"
                                f"<p><a href='/account'>Your account</a></p>", user={"user": name}),
                      headers=[("Set-Cookie", f"session={cookie}; Path=/; SameSite=Lax")])

        def account(self, q):
            u = self.user()
            if not u:
                return self.redirect("/login")
            name = str(u.get("user", ""))
            with lab.lock:
                rows = lab.db.execute("SELECT id, item FROM orders WHERE owner = ?", (name,)).fetchall()
            items = "".join(f"<li><a href='/account/orders?id={i}'>Order #{i}</a> - {html.escape(t)}</li>"
                            for i, t in rows) or "<li>No orders yet.</li>"
            self.html("Your account", f"""<h1>Your account</h1><div class="card"><p>Role: {html.escape(
                str(u.get('role', '')))}</p><h3>Your orders</h3><ul>{items}</ul></div>""")

        def order(self, q):
            u = self.user()
            if not u:
                return self.redirect("/login")
            try:
                oid = int(q.get("id", "0"))
            except ValueError:
                oid = 0
            # THE BUG (idor): the order is fetched by id alone - whose it is never checked.
            with lab.lock:
                row = lab.db.execute("SELECT id, owner, item, total, note FROM orders WHERE id = ?", (oid,)).fetchone()
            if not row:
                return self.html("Order", "<h1>No such order</h1>", 404)
            i, owner, item, total, note = row
            self.html(f"Order #{i}", f"""<h1>Order #{i}</h1><div class="card"><p>Customer: {html.escape(owner)}</p>
<p>{html.escape(item)} - £{total / 100:.2f}</p><p>Delivery note: {html.escape(note)}</p></div>""")

        def admin(self, q):
            u = self.user()
            # THE BUG (cookie-role): the role comes from a cookie the browser can rewrite.
            if not u or u.get("role") != "admin":
                return self.html("Admin", "<h1>Admin</h1><p>Staff only. Your role does not allow this page.</p>", 403)
            self.html("Admin", f"""<h1>Admin</h1><div class="card"><p>Takings today: £412.50</p>
<span class="flag">{lab.flag('cookie-role')}</span></div>""")

        def checkout_page(self, q, message: str = ""):
            opts = "".join(f"<option value='{b[0]}' data-price='{b[3]}'>{html.escape(b[1])} - £{b[3] / 100:.2f}"
                           f"</option>" for b in BOOKS)
            msg = f"<div class='card'>{message}</div>" if message else ""
            self.html("Checkout", f"""<h1>Checkout</h1>{msg}
<form method="post" action="/checkout" class="card" id="buy">
<label>Book<br><select name="book" id="book">{opts}</select></label><br>
<input type="hidden" name="price" id="price" value="{BOOKS[0][3]}">
<label>Quantity<br><input name="qty" id="qty" type="number" min="1" max="5" value="1"></label><br>
<button>Pay now</button></form>
<script>
var s=document.getElementById('book'),p=document.getElementById('price');
s.addEventListener('change',function(){{p.value=s.selectedOptions[0].dataset.price}});
document.getElementById('buy').addEventListener('submit',function(e){{
  var q=+document.getElementById('qty').value; if(q<1||q>5){{e.preventDefault();alert('1 to 5 copies')}}}});
</script>""")

        def checkout(self, f):
            try:
                book = int(f.get("book", "0"))
                price = int(f.get("price", "0"))
                qty = int(f.get("qty", "1"))
            except ValueError:
                return self.checkout_page({}, "<p class='err'>Those numbers did not read.</p>")
            real = next((b for b in BOOKS if b[0] == book), None)
            if real is None:
                return self.checkout_page({}, "<p class='err'>No such book.</p>")
            # THE BUG (client-price): the price the server charges is the one the browser sent.
            total = price * qty
            msg = f"<p>Charged £{total / 100:.2f} for {qty} x {html.escape(real[1])}. Thank you!</p>"
            if price < real[3] or qty < 1:
                msg += (f"<p>That book costs £{real[3] / 100:.2f}. The shop charged what your browser said.</p>"
                        f"<span class='flag'>{lab.flag('client-price')}</span>")
            self.checkout_page({}, msg)

        def search(self, q):
            term = q.get("q", "")
            results = ""
            if term:
                with lab.lock:
                    rows = lab.db.execute("SELECT id, title FROM books WHERE title LIKE ?", (f"%{term}%",)).fetchall()
                results = "".join(f"<li><a href='/book/{i}'>{html.escape(t)}</a></li>" for i, t in rows) \
                    or "<li>Nothing found.</li>"
                # THE BUG (xss-reflected): the search words go back into the page as HTML, unescaped.
                results = f"<h3>Results for {term}</h3><ul>{results}</ul>"
            self.html("Search", f"""<h1>Search</h1><form class="card" action="/search"><input name="q" value=""
placeholder="Title"> <button>Search</button></form>{results}""")

        def books(self, q):
            cat = q.get("category", "")
            # THE BUG (sqli-union): the category is pasted into the SQL text.
            sql = "SELECT title, price FROM books" + (f" WHERE category = '{cat}'" if cat else "") + " ORDER BY id"
            try:
                with lab.lock:
                    rows = lab.db.execute(sql).fetchall()
            except sqlite3.Error as e:
                return self.html("Catalogue", f"<h1>Catalogue</h1><p class='err'>Database error: "
                                              f"{html.escape(str(e))}</p>", 500)
            cats = "".join(f"<a href='/books?category={c}'>{c}</a> · " for c in
                           ("programming", "nature", "cooking", "fiction"))
            items = "".join(f"<tr><td>{html.escape(str(t))}</td><td>{html.escape(str(p))}</td></tr>" for t, p in rows)
            self.html("Catalogue", f"""<h1>Catalogue</h1><p>{cats}<a href='/books'>all</a></p>
<table class="card"><tr><th>Title</th><th>Price (pence)</th></tr>{items}</table>""")

        def book(self, bid: int, q):
            b = next((x for x in BOOKS if x[0] == bid), None)
            if b is None:
                return self.html("Not found", "<h1>No such book</h1>", 404)
            with lab.lock:
                rows = lab.db.execute("SELECT name, body FROM reviews WHERE book = ? ORDER BY id", (bid,)).fetchall()
            # THE BUG (xss-stored): reviews are stored and shown as HTML; the filter only strips <script> tags.
            reviews = "".join(f"<div class='card'><b>{html.escape(n)}</b><p>{body}</p></div>" for n, body in rows) \
                or "<p>No reviews yet.</p>"
            self.html(b[1], f"""<h1>{html.escape(b[1])}</h1><p>by {html.escape(b[2])} - £{b[3] / 100:.2f}</p>
<h2>Reviews</h2>{reviews}
<form method="post" action="/book/{bid}/review" class="card"><label>Name<br><input name="name"></label><br>
<label>Review<br><textarea name="body" rows="3" cols="50"></textarea></label><br><button>Post review</button>
</form>""")

        def review(self, bid: int, f):
            if not any(x[0] == bid for x in BOOKS):
                return self.html("Not found", "<h1>No such book</h1>", 404)
            name = f.get("name", "")[:60] or "Anonymous"
            body = f.get("body", "")[:2000]
            body = re.sub(r"(?i)</?script[^>]*>", "", body)  # the "filter": scripts tags only
            with lab.lock:
                lab.db.execute("INSERT INTO reviews (book, name, body) VALUES (?, ?, ?)", (bid, name, body))
                lab.db.commit()
            self.redirect(f"/book/{bid}")

        def download(self, q):
            name = q.get("file", "")
            if not name:
                return self.html("Downloads", """<h1>Downloads</h1><ul class="card">
<li><a href="/download?file=catalog.txt">catalog.txt</a></li>
<li><a href="/download?file=opening-hours.txt">opening-hours.txt</a></li></ul>""")
            # THE BUG (path-traversal): "../" is removed ONCE, then the name is joined to the folder.
            cleaned = name.replace("../", "")
            full = posixpath.normpath(posixpath.join("/srv/bramble/files/", cleaned))
            files = _vfs(lab.secret)
            if full not in files:
                return self.send(404, f"No such file: {full}\n", ctype="text/plain")
            self.send(200, files[full], ctype="text/plain")

        def logout(self, q):
            nxt = q.get("next", "/") or "/"
            clear = [("Set-Cookie", "session=; Path=/; Max-Age=0")]
            host = urlsplit(nxt).netloc
            if host and host.split(":")[0] not in LOOPBACK:
                # THE BUG (open-redirect): any address is accepted. Here we stop short of sending you there.
                link = html.escape(nxt)
                return self.send(200, page(lab, "Leaving", f"""<h1>Signed out</h1><div class="card"><p>The shop was
about to send you to <b>{link}</b> - a site it does not own. A phishing email could use a real Bramble Books link to
land people there.</p><span class="flag">{lab.flag('open-redirect')}</span></div>"""), headers=clear)
            return self.redirect(nxt if nxt.startswith("/") else "/", headers=clear)

        def xss_proof(self, q):
            if q.get("n") != proof_nonce(lab.secret):
                return self.send(403, "", ctype="text/plain")
            got = urlsplit(q.get("page", ""))
            params = {k: v[0] for k, v in parse_qs(got.query, keep_blank_values=True).items()}
            if got.path == "/search" and re.search(r"<\s*[a-z]", params.get("q", ""), re.I):
                return self.send(200, lab.flag("xss-reflected"), ctype="text/plain")
            m = re.fullmatch(r"/book/(\d+)", got.path)
            if m:
                with lab.lock:
                    rows = lab.db.execute("SELECT body FROM reviews WHERE book = ?", (int(m.group(1)),)).fetchall()
                if any(re.search(r"<\s*[a-z][^>]*\bon[a-z]+\s*=", body, re.I) or re.search(r"<\s*script", body, re.I)
                       for (body,) in rows):
                    return self.send(200, lab.flag("xss-stored"), ctype="text/plain")
            self.send(404, "", ctype="text/plain")

    return Handler


def serve(port: int = DEFAULT_PORT, secret: str = "", host: str = "127.0.0.1") -> ThreadingHTTPServer:
    """Make the server (not started). Loopback only: anything else is refused."""
    if host not in LOOPBACK:
        raise ValueError("The Web Lab only ever listens on this computer (127.0.0.1).")
    if not secret:
        raise ValueError("The Web Lab needs its secret.")
    lab = Lab(secret)
    server = ThreadingHTTPServer((host, port), make_handler(lab))
    server.daemon_threads = True
    server.lab = lab  # type: ignore[attr-defined]
    return server


def main() -> None:
    port = int(os.environ.get("WEBLAB_PORT") or DEFAULT_PORT)
    secret = os.environ.get("WEBLAB_SECRET") or ""
    server = serve(port, secret)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

