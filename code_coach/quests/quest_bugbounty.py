"""Bug bounty hunter (web): the skills Hacker101 and HackerOne lean on, in the order they pay off.

How the web works first (what the server sends, HTML, reading JavaScript), then changing what you send (requests,
JSON, cookies, encodings, a little Python and SQL), then the classic bugs. Ends by pointing at Hacker101, which this
does not replace.
"""

from code_coach.quests import Quest, brain, chapter, of, wb

ORDER = 10

QUEST = Quest(
    id="bugbounty",
    title="Bug bounty hunter (web)",
    goal="Read websites the way a hunter does, then find real bugs on HackerOne.",
    blurb="How the web works, JavaScript you can read, requests you can change, then XSS and SQL injection. "
          "A warm-up for Hacker101, not a replacement for it.",
    after="Next: Hacker101's free CTF (start on the easy levels) and its video lessons, then a HackerOne program "
          "with a wide scope. Only ever test what a program's scope allows.",
    chapters=(
        chapter(
            "Beginner: read what the site sends",
            "Page source, HTML that does not do what it looks like, the first JavaScript, and the first four flags.",
            of("weblab", "source-comment", "robots", "response-header", "js-secret"),
            of("styles", "html-entities-are-text", "html-nested-anchor", "html-p-cannot-hold-a-div",
               "html-li-autocloses", "css-source-order"),
            of("drills", "drill-skeleton", "drill-label-input", "drill-list-and-links"),
            wb("javascript", "1-25"),
            brain("javascript", "eval", "truthy", "type", "equal", "str_case", "str_split"),
            of("predict", "js-typeof", "js-plus-minus", "predict-js-parseint-stops"),
        ),
        chapter(
            "Building up: change what you send",
            "JSON, URLs, async code and coercion in JavaScript; Python for scripted requests; SQL you can read; "
            "then tamper with cookies, ids and prices.",
            of("weblab", "js-endpoint", "cookie-role", "idor", "client-price", "open-redirect"),
            wb("javascript", "js-template", "js-json", "js-url", "js-regex", "js-null-undefined", "js-optional-chain",
               "js-truthy", "js-coercion", "js-closure", "js-async", "js-promise-then"),
            wb("python", "json-round", "base64-use", "urlparse-use", "hashlib-use", "py-web-url", "py-web-status",
               "py-web-headers", "py-web-request", "py-web-cookies", "py-script-http"),
            brain("javascript", "str_find", "str_replace", "str_codes", "col_lookup", "col_nested", "fn_closure"),
            brain("sql", "sql_count", "sql_null", "sql_join", "sql_order"),
            of("errors", "err-json-parse", "err-js-nested-missing-field", "err-js-set-on-undefined"),
            of("predict", "predict-jsnd-json-parse-strict", "predict-jsa-promise-before-timer", "js-promise-chain"),
            of("magnets", "magnet-sql-create-insert-select", "magnet-sql-select-clause-order", "magnet-sql-join-on"),
        ),
        chapter(
            "Ready for Hacker101: break in",
            "Cross-site scripting, SQL injection and path traversal, with the regex, SQL and Python that make "
            "them quicker to find.",
            of("weblab", "xss-reflected", "sqli-login", "xss-stored", "sqli-union", "path-traversal"),
            of("regex", "rx-anchors", "rx-alternation", "rx-word-boundary", "rx-lazy", "rx-negative-lookahead",
               "rx-email", "rx-ipv4"),
            brain("sql", "sql_case", "sq_set", "sq_sub", "sq_pat"),
            wb("python", "regex-search", "regex-findall", "py-script-args", "py-script-json", "py-web-api",
               "py-web-template", "py-script-async"),
            wb("javascript", "js-rx-match", "js-rx-replace", "js-node-http", "js-node-routes"),
            of("cases", "case-library", "case-receipts"),
        ),
    ),
)
