"""Bug bounty hunter (web): the skills Hacker101 and HackerOne lean on, in the order they pay off.

JavaScript from the first line, then what the server sends, then changing what you send (requests, JSON, cookies,
encodings, a little Python and SQL), then the classic bugs. Ends by pointing at Hacker101, which this does not replace.
The last chapter (2026-12-18) is the step from practice to doing it for real: the Web Lab's second set (logins, tokens,
resets, business logic, SSRF) beside the Security cards on scope, reports, method and a Linux workstation.

Order inside a chapter (the user, 2026-12-23: the Web Lab is far harder than the beginner material, and HTML/CSS does not
belong before the Workbook or Brain Drills): Workbook and Brain Drills, then the other quizzes, and the Web Lab last.
"""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 10

QUEST = Quest(
    id="bugbounty",
    title="Bug bounty hunter (web)",
    goal="Read websites the way a hunter does, then find real bugs on HackerOne.",
    blurb="JavaScript you can read, how the web works, requests you can change, then XSS and SQL injection. "
          "A warm-up for Hacker101, not a replacement for it.",
    after="Next: Hacker101's free CTF (start on the easy levels) and its video lessons, then a HackerOne program "
          "with a wide scope - a disclosure program (VDP) is a gentle first target. Only ever test what a "
          "program's scope allows.",
    chapters=(
        chapter(
            "Beginner: JavaScript from the first line",
            "The language every web page runs, a few Workbook pages at a time, with quick drills in between.",
            wb("javascript", "1-8"),
            brain("javascript", "eval", "truthy"),
            wb("javascript", "9-16"),
            brain("javascript", "type", "equal"),
            wb("javascript", "17-25"),
            brain("javascript", "str_case", "str_split"),
            of("predict", "js-typeof", "js-plus-minus", "predict-js-parseint-stops"),
        ),
        chapter(
            "Read what the site sends",
            "Now the page itself: type some HTML, see where it does not do what it looks like, then find your first "
            "five flags in the Web Lab.",
            of("drills", "drill-skeleton", "drill-label-input", "drill-list-and-links"),
            of("styles", "html-entities-are-text", "html-nested-anchor", "html-p-cannot-hold-a-div",
               "html-li-autocloses", "css-source-order"),
            of("weblab", "source-comment", "robots", "response-header", "js-secret", "verbose-error"),
        ),
        chapter(
            "Building up: change what you send",
            "JSON, URLs, async code and coercion in JavaScript; Python for scripted requests; SQL you can read; "
            "then tamper with cookies, ids and prices.",
            wb("javascript", "js-template", "js-json", "js-url", "js-regex", "js-null-undefined", "js-optional-chain",
               "js-truthy", "js-coercion", "js-closure", "js-async", "js-promise-then"),
            wb("python", "json-round", "base64-use", "urlparse-use", "hashlib-use", "py-web-url", "py-web-status",
               "py-web-headers", "py-web-request", "py-web-cookies", "py-script-http"),
            brain("javascript", "str_find", "str_replace", "str_codes", "col_lookup", "col_nested", "fn_closure"),
            brain("sql", "sql_count", "sql_null", "sql_join", "sql_order"),
            of("errors", "err-json-parse", "err-js-nested-missing-field", "err-js-set-on-undefined"),
            of("predict", "predict-jsnd-json-parse-strict", "predict-jsa-promise-before-timer", "js-promise-chain"),
            of("magnets", "magnet-sql-create-insert-select", "magnet-sql-select-clause-order", "magnet-sql-join-on"),
            of("weblab", "js-endpoint", "cookie-role", "idor", "client-price", "open-redirect"),
        ),
        chapter(
            "Ready for Hacker101: break in",
            "Cross-site scripting, SQL injection and path traversal, with the regex, SQL and Python that make "
            "them quicker to find.",
            wb("python", "regex-search", "regex-findall", "py-script-args", "py-script-json", "py-web-api",
               "py-web-template", "py-script-async"),
            wb("javascript", "js-rx-match", "js-rx-replace", "js-node-http", "js-node-routes"),
            brain("sql", "sql_case", "sq_set", "sq_sub", "sq_pat"),
            of("regex", "rx-anchors", "rx-alternation", "rx-word-boundary", "rx-lazy", "rx-negative-lookahead",
               "rx-email", "rx-ipv4"),
            of("cases", "case-library", "case-receipts"),
            of("weblab", "xss-reflected", "sqli-login", "xss-stored", "sqli-union", "path-traversal"),
        ),
        chapter(
            "Going pro: real programs, real rules",
            "Bugs that pay in real programs - fields nobody asked for, codes with no limit, coupons that stack, "
            "tokens that sign themselves, poisoned reset links and server-side requests - and the craft around "
            "them: scope, reports, recon and a Linux workstation.",
            concepts("python", "bb-rules", "bb-linux", "bb-method"),
            concepts("python", "bb-reports"),
            of("weblab", "mass-assignment", "pin-brute", "coupon-stack", "ssrf", "jwt-none", "reset-host"),
        ),
    ),
)
