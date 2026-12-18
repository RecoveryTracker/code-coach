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
    "auth": "Logins, tokens and resets",
    "input": "Change what you send",
    "logic": "Rules the shop forgot to enforce",
    "xss": "Cross-site scripting (XSS)",
    "sql": "SQL injection",
    "server": "Make the server fetch for you",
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
        "verbose-error", "Make it crash", 1, "recon", "/api/books/1",
        "The catalogue has a JSON API: /api/books/1 is the first book. It expects a number. Developers rarely "
        "test what happens when it gets something else.",
        ("Open /api/books/1, then change the 1 to another book's number. What shape is each answer?",
         "Now give it something that is not a number at all, such as a word.",
         "Open /api/books/abc and read the whole error page: debug mode prints more than the error."),
        "The server crashed on a word where it wanted a number, and because debug mode was left on it showed the "
        "traceback and the function's local values - one of them a key.",
        "Turn debug mode off in production and show a plain error page; log the details on the server instead. "
        "Check input (is it a number?) and answer 400 or 404 rather than crashing.",
        "Stack traces in production are information disclosure. Programs rate them by what leaks: a framework "
        "version is informational, a working key or password can be High. Always show what the leak lets you do.",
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
        "mass-assignment", "Fields nobody asked for", 2, "access", "/account/profile",
        "Sign in as guest and open your profile. The form has two boxes. The profile the app reads back from "
        "/api/profile has more fields than that.",
        ("Compare the form's fields with what /api/profile returns. Which field is not on the form?",
         "The server saves whatever fields the request carries. What if your request names one more?",
         "Send the form with an extra field: in DevTools add <input name=role value=admin> inside the form, or "
         "fetch('/account/profile',{method:'POST',body:new URLSearchParams({display_name:'g',role:'admin'})})"),
        "The server copied every field in the request onto your profile, including role, which the form never "
        "showed. This is mass assignment: the code trusted the request to contain only what the form had.",
        "List the fields a user may change (an allow-list: display_name and email) and copy only those. Never "
        "bind a whole request body onto a database record.",
        "Mass assignment turns up in APIs built with frameworks that bind JSON to models. Hunters compare what an "
        "API returns with what it accepts, and add fields like role, is_admin, verified or balance.",
    ),
    Challenge(
        "pin-brute", "Only a thousand codes", 2, "auth", "/staff/door",
        "The staff door takes a 3-digit code. A person would give up after a few guesses. A short script "
        "does not get tired.",
        ("Try a wrong code. Does anything stop you trying again - a delay, a lockout, a counter?",
         "There are only 1000 codes, 000 to 999. Format a number with three digits: f\"{n:03d}\" in Python.",
         "In Python: import urllib.request, urllib.parse; loop n over range(1000), POST pin=f\"{n:03d}\" to "
         "/staff/door, stop when the reply does not say Wrong code."),
        "Nothing limited how many codes you could try, and the space was tiny, so trying every one took seconds. "
        "That is a brute-force attack.",
        "Limit attempts (lock or slow down after a few failures, per account and per address), use long secrets, "
        "and alert someone on repeated failures. Short codes need a lockout to mean anything.",
        "Missing rate limits on logins, one-time codes and coupon checks are common reports, but many programs "
        "exclude plain rate-limit findings: show a real impact, like guessing a code, and read the scope first.",
    ),
    Challenge(
        "coupon-stack", "Ten percent, twice", 2, "logic", "/coupons",
        "WELCOME10 takes 10% off, and the page says each code works once per order. Get more than 10% off "
        "with that one coupon.",
        ("Apply WELCOME10. Then try WELCOME10,WELCOME10. What does the shop say about the second one?",
         "The shop has two rules: is this code valid, and has it been used already? Do both rules compare the "
         "code the same way?",
         "Try WELCOME10,welcome10,Welcome10 - the validity check ignores case, the used-once check does not."),
        "The two checks disagreed about what makes codes the same. One ignored case and the other did not, so "
        "one coupon passed as several.",
        "Normalise once, at the start (strip and upper-case the code), then do every check on that one value. "
        "Better still, record coupon use on the server per order and per account.",
        "Business-logic bugs like stacking discounts, reusing gift cards or skipping a payment step are found "
        "by reading the rules and trying edge cases, not by scanners. Programs often pay well for direct money loss.",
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
    Challenge(
        "ssrf", "The server fetches for you", 3, "server", "/api/preview?url=http://bramble.local/book/3",
        "The link preview fetches a page and returns its title. The fetching happens on the shop's server, so "
        "it can reach addresses you cannot. Internal addresses are blocked - some of them.",
        ("Try the preview with a book link, then with http://localhost/. What does the block-list cover?",
         "Shops in the cloud have a metadata service at a special link-local address, 169.254.169.254, "
         "that hands the server its own credentials. Is that address on the list?",
         "url=http://169.254.169.254/latest/meta-data/ and follow the listing down: iam/, "
         "security-credentials/, then the role name it shows."),
        "Server-side request forgery: you chose where the server's request went. The block-list named this "
        "machine but not the metadata address, which answered with the server's cloud credentials.",
        "Allow-list what previews may reach (public http(s) on normal ports), resolve the host and refuse private "
        "and link-local ranges after resolving, and make metadata services require a token (such as IMDSv2).",
        "SSRF is often High or Critical when it reaches cloud metadata or internal admin panels. Reports show "
        "a harmless proof (a hostname, not live keys used), and say plainly what could be reached.",
    ),
    Challenge(
        "jwt-none", "A token that signs itself", 3, "auth", "/account/api",
        "Signed in as guest, the shop gives you an API token for its phone app: a JWT. /api/me reads it and says "
        "who you are. A JWT names the algorithm that signed it, in a header the client sends.",
        ("A JWT is three base64url parts joined by dots: header, payload, signature. Decode the first two.",
         "The header says alg: HS256. Some servers also accept alg: none, which means no signature at all.",
         "Make header {\"alg\":\"none\",\"typ\":\"JWT\"} and payload {\"sub\":\"guest\",\"role\":\"admin\"}, base64url each "
         "(no = padding), join as header.payload. (keep the final dot) and send it to /api/me."),
        "The server let the token choose how it was checked, and alg none means \"do not check\". So a payload "
        "you wrote yourself, with role admin, was believed.",
        "Fix the algorithm on the server (accept HS256 only, or your one key type) and reject anything else, "
        "using a maintained JWT library with verification on. Keep the role on the server where you can.",
        "JWT flaws (alg none, weak HMAC secrets, keys confused between RS256 and HS256, unchecked expiry) are a "
        "classic route to account takeover. Decode every token you see; tools like jwt.io's debugger help read them.",
    ),
    Challenge(
        "reset-host", "Whose link is it?", 3, "auth", "/forgot",
        "Forgot your password? The shop emails a reset link with a secret token in it. The link has to start "
        "with the shop's address - and the shop works that out from your request.",
        ("Every request carries a Host header saying which site it is for. Your browser fills it in; other tools "
        "let you write your own.",
         "Ask for a reset for the admin account, but say the site is one you own. The browser cannot change Host, "
         "but curl -H and Burp/Caido's repeater can (some apps read X-Forwarded-Host too).",
         "curl -X POST http://127.0.0.1:8780/forgot -H \"Host: attacker.example\" -d username=admin"),
        "The reset link was built from the Host header you sent, so the admin's email pointed at your server, and "
        "clicking it handed you their reset token. This is password-reset poisoning.",
        "Build links from a fixed, configured site address, never from request headers. Only trust "
        "X-Forwarded-Host from your own proxy, and expire reset tokens quickly after one use.",
        "Host header poisoning in password resets can be account takeover, rated High or Critical. Use an "
        "address you control to show the token arriving, and only ever target your own test accounts.",
    ),
)

BY_ID = {c.id: c for c in CHALLENGES}
