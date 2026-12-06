"""The Web Lab's challenges: one bug in Bramble Books (site.py) each, easiest first.

Each says where to start and what to look for, offers three hints (each gives a little more; the third all but solves
it), and - once the flag is in - why it worked, how a developer fixes it, and how the same bug shows up in a real
HackerOne report. `tests/test_weblab.py` exploits every one against the real site and requires its flag.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Challenge:
    id: str
    title: str
    level: int  # 1 look around, 2 change what you send, 3 bend a filter
    skill: str  # the SKILLS key
    start: str  # the path to open first
    brief: str
    hints: tuple[str, str, str]
    why: str
    fix: str
    h1: str


SKILLS = {
    "recon": "Read what the site already sends you",
    "js": "Read the JavaScript",
    "access": "Who is allowed to see what",
    "input": "Change what you send",
    "xss": "Cross-site scripting (XSS)",
    "sql": "SQL injection",
}

CHALLENGES: tuple[Challenge, ...] = (
    Challenge(
        "source-comment", "Left in the page", 1, "recon", "/",
        "The home page looks finished. Developers leave notes in places a visitor never sees - "
        "but your browser downloads them anyway.",
        ("What you see on screen is not all the browser received.",
         "Open the page's source: Ctrl+U, or right-click > View page source.",
         "Look for an HTML comment: it starts with <!-- and ends with -->."),
        "HTML comments are sent to every visitor; the browser just does not draw them. Anything in the source - "
        "comments, hidden inputs, disabled buttons - is public.",
        "Strip comments in the build step, and never put secrets in front-end code at all: if the browser gets it, "
        "the user has it.",
        "Rarely a bounty by itself, but leaked internal hostnames, staging URLs or keys in comments often start a "
        "chain. Hunters read the source of every page as routine reconnaissance.",
    ),
    Challenge(
        "robots", "Please don't look here", 1, "recon", "/robots.txt",
        "Sites tell search engines which paths to skip. That list is public, and it says exactly where the "
        "interesting pages are.",
        ("Every site may have a file at a fixed address for web crawlers.",
         "Open /robots.txt on the lab.",
         "Visit each path it lists under Disallow."),
        "robots.txt is a polite request to crawlers, not a lock. Listing a path there advertises it.",
        "Protect private pages with real access control (a login and a server-side check), and keep them out of "
        "robots.txt rather than listing them.",
        "Standard first-hour recon on any program: robots.txt, sitemap.xml and /.well-known/ often point at admin "
        "panels, old APIs and forgotten staging pages.",
    ),
    Challenge(
        "response-header", "Read the headers", 1, "recon", "/",
        "The home page asks the shop's API whether it is open. The answer has a body - and headers you never see "
        "unless you look.",
        ("Open DevTools (F12) on the home page and go to the Network tab, then reload.",
         "Find the request the page's JavaScript makes to /api/status and click it.",
         "Read its Response Headers. One of them is not a standard header."),
        "Every response carries headers. Debug headers left on in production leak build ids, internal hosts, "
        "user ids - here, a flag.",
        "Remove debug headers in production, and send only what the browser needs (no Server versions, no traces).",
        "Information disclosure. Low severity on its own, but version and host headers tell a hunter what software "
        "to look up known bugs for.",
    ),
    Challenge(
        "js-secret", "A key in the bundle", 1, "js", "/static/app.min.js",
        "The shop's script is minified - squashed onto one line so it loads fast. It still holds everything the "
        "developers put in it, including a configuration object.",
        ("Open the script the home page loads: /static/app.min.js (or Sources in DevTools).",
         "Minified code is hard to read; DevTools' Sources tab has a {} button that pretty-prints it.",
         "Look at the configuration object at the top: the maps provider has a key."),
        "Anything shipped to the browser is readable, minified or not. Minifying is compression, not encryption.",
        "Keep secret keys on the server and call the third-party API from there. Keys that must be public "
        "(maps, analytics) should be restricted by domain and quota in the provider's dashboard.",
        "Leaked API keys in JavaScript bundles are one of the most common reports. Hunters grep bundles for 'key', "
        "'token', 'secret', 'apiKey' and test whether the key actually works before reporting.",
    ),
    Challenge(
        "js-endpoint", "The hidden endpoint", 2, "js", "/static/app.min.js",
        "The same script knows about an API the page never calls - its feature is switched off. Switched off in "
        "the browser does not mean switched off on the server.",
        ("Read app.min.js for every path it could fetch, not only the ones it does fetch.",
         "There is a function that is only called when a feature flag is true. What address does it fetch?",
         "Join the apiBase to that path and open it yourself: /api/internal/..."),
        "The feature flag only hid the call in the browser. The endpoint itself answers anyone who asks.",
        "Every endpoint must check on the SERVER who is calling (staff only here). Remove code for unreleased "
        "features from public bundles.",
        "Mining JavaScript for endpoints is how many high-value bugs start: internal, admin and 'v2' APIs that "
        "were never meant to be called directly and do no access checks.",
    ),
    Challenge(
        "cookie-role", "Promote yourself", 2, "access", "/admin",
        "Sign in with the demo account (guest / guest) and try /admin. The shop remembers who you are in a "
        "cookie. Have a look at what is in it.",
        ("DevTools > Application (Chrome) or Storage (Firefox) > Cookies shows the session cookie.",
         "The value is base64. Decode it (atob('...') in the Console) - it is JSON you can read.",
         "Change role to admin, base64 it again (btoa(...)), save it as the cookie's new value, open /admin."),
        "The server trusted a cookie the browser controls. Base64 is an encoding, not a lock: anyone can decode, "
        "edit and re-encode it.",
        "Keep the role on the server (a random session id that maps to server-side data), or sign the cookie "
        "(an HMAC or a signed token such as a properly verified JWT) and reject any that do not verify.",
        "Privilege escalation through tampered cookies or tokens (unsigned JWTs, 'alg: none', role fields in "
        "local storage) pays well: it is usually rated High.",
    ),
    Challenge(
        "idor", "Someone else's order", 2, "access", "/account",
        "Signed in as guest, your account lists one order. The address of that order has a number in it.",
        ("Open your order and look at the address bar.",
         "Order numbers are counted up. What happens with a smaller one?",
         "Try /account/orders?id=1001."),
        "The page fetched the order by its id and never checked it belonged to you: an Insecure Direct Object "
        "Reference (IDOR).",
        "Check ownership on the server for every object: WHERE id = ? AND owner = <the signed-in user>. "
        "Unguessable ids help but are not the fix.",
        "IDOR is one of the most reported bug classes on HackerOne. Hunters make two accounts and try each one's "
        "ids from the other - every number in a URL or a JSON body is worth changing.",
    ),
    Challenge(
        "client-price", "Name your own price", 2, "input", "/checkout",
        "The checkout form works out the price in your browser and sends it along with your order. "
        "Pay less than the book costs.",
        ("View the page source: what fields does the form send? One of them is hidden.",
         "In DevTools Elements, edit the hidden input's value before pressing Pay - or in the Network tab use "
         "'Edit and Resend' (Firefox) / copy the request as fetch (Chrome) and change it.",
         "Send price=1 with any book, or in the Console: "
         "fetch('/checkout',{method:'POST',body:new URLSearchParams({book:1,price:1,qty:1})})"),
        "The server charged the price the browser sent. Anything in a request - hidden fields, disabled inputs, "
        "JavaScript checks - can be changed before it is sent.",
        "The server looks the price up itself from the book id, and validates every field (qty between 1 and 5) "
        "on the server. Browser checks are for convenience only.",
        "Business-logic bugs - negative quantities, prices, discounts applied twice - are a large share of real "
        "payouts, and scanners cannot find them; reading the request can.",
    ),
    Challenge(
        "open-redirect", "Sent elsewhere", 2, "input", "/logout?next=/",
        "Signing out takes you back to the address in next. Where else will it send you?",
        ("Look at the Sign out link's address.",
         "next is a path today. What if it were a whole web address?",
         "Try /logout?next=https://example.com/"),
        "The site redirected to any address it was given. A link that really starts with the shop's domain can "
        "land a victim on a look-alike phishing page.",
        "Only redirect to paths on your own site (start with a single /, not //), or to an allow-list of hosts.",
        "Often low severity alone, but open redirects are chained with OAuth flows to steal login tokens, which "
        "turns them into High or Critical.",
    ),
    Challenge(
        "xss-reflected", "Your script, their page", 2, "xss", "/search",
        "Search for a book. Then look at how your words appear on the results page - and in its source. "
        "Make the page run alert().",
        ("Search for <b>moth</b>. Did the word come out bold?",
         "If HTML in the search comes out as HTML, so does a script.",
         "Search for <img src=x onerror=alert(1)> (or <script>alert(1)</script>)."),
        "The search words were written into the page without escaping, so the browser read them as HTML and ran "
        "your script. Sent to someone else as a link, it would run as them, on this site.",
        "Escape output for where it goes: < becomes &lt; in HTML (every template engine does this by default - "
        "never switch it off for user input). A Content-Security-Policy is a second line of defence.",
        "XSS is the most common beginner bug on HackerOne. Reports need a proof of concept - alert(document.domain) "
        "is the convention - and impact (what an attacker could do as the victim).",
    ),
    Challenge(
        "sqli-login", "Sign in as admin", 2, "sql", "/login",
        "There is an admin account. You do not know its password and you do not need it. "
        "The login builds a SQL query from what you type.",
        ("Type a single quote ' as the username. What does the error tell you?",
         "The query is ... WHERE username = '<you>' AND password = '<you>'. How could you end it early?",
         "Username admin'-- and any password: -- starts a SQL comment, so the password check is never read."),
        "Your input became part of the SQL. The quote closed the string and -- commented out the password check.",
        "Use parameterised queries (placeholders: WHERE username = ? AND password = ?) - the database then treats "
        "input only as data. And store password hashes, never passwords.",
        "SQL injection is less common in modern frameworks but still found, usually Critical. Error messages that "
        "show the query (as here) make it far easier - showing them is a bug of its own.",
    ),
    Challenge(
        "xss-stored", "It stays on the page", 3, "xss", "/book/1",
        "Reviews are saved and shown to every visitor. The developers added a filter that removes script tags. "
        "Make the review page run alert() anyway.",
        ("Post a review with <b>bold</b>. Is HTML kept?",
         "The filter only removes <script> tags. Other HTML can run JavaScript too, through event attributes.",
         "Post <img src=x onerror=alert(1)> as a review, then open the book's page."),
        "Stored XSS: the review was saved and served as HTML to everyone. The filter blocked one tag, but "
        "onerror on an image runs script just as well.",
        "Escape on output (as for reflected XSS). If you must allow some HTML, use a maintained sanitiser with an "
        "allow-list (DOMPurify, bleach), never a hand-written block-list.",
        "Stored XSS is rated higher than reflected: it hits every visitor with no link to click. Bypassing a "
        "weak filter is a classic report.",
    ),
    Challenge(
        "sqli-union", "Read another table", 3, "sql", "/books?category=fiction",
        "The catalogue filters by category, and the category goes straight into SQL. The shop also has a table of "
        "staff secrets. Make the catalogue list them.",
        ("Add a quote to the category in the address. The error is your friend.",
         "UNION joins a second SELECT's rows onto the first; it must have the same number of columns (2 here). "
         "SQLite lists its tables in sqlite_master.",
         "category=x' UNION SELECT label, value FROM staff_secrets--  (find table names with "
         "x' UNION SELECT name, sql FROM sqlite_master--)"),
        "The category was pasted into the query, so you could append a UNION SELECT that read any table, and -- "
        "cut off the rest of the query.",
        "Parameterised queries again (WHERE category = ?). Give the app's database user only the rights it needs, "
        "so even a successful injection reaches little.",
        "UNION-based injection is how a SQLi report shows impact: reading data from tables the page never meant to "
        "show. Tools like sqlmap automate it, but programs want you to understand and minimise it.",
    ),
    Challenge(
        "path-traversal", "Climb out of the folder", 3, "input", "/download",
        "Downloads are read from the shop's files folder by name. The shop's secrets live in its config folder, "
        "next door. The developers strip ../ from the name - once.",
        ("Download a file and look at the address. Then ask for a file that does not exist: the error says which "
        "path it tried.",
         "../ means 'the folder above'. Watch what the filter leaves when ../ is removed from ....//",
         "file=....//config/secrets.txt  (the filter removes the inner ../ and leaves ../)"),
        "The name was joined to a folder path, so ../ climbed out of it. Removing ../ once is not enough: what "
        "remains can form a new ../.",
        "Never build paths from input. Map names to files with an allow-list, or resolve the full path and "
        "check it is still inside the folder (os.path.realpath + a prefix check) before opening it.",
        "Path traversal / Local File Inclusion is usually High: reading config files leaks keys and passwords. "
        "Hunters try ../, encoded %2e%2e%2f, ....//, and absolute paths.",
    ),
)

BY_ID = {c.id: c for c in CHALLENGES}
