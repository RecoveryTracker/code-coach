"""Back-end and scripting (Python): scripts that do real work, web servers and HTTP, then code that holds up."""

from code_coach.quests import Quest, chapter, concepts, of, wb

ORDER = 116

QUEST = Quest(
    id="backend",
    title="Back-end and scripting (Python)",
    goal="Write the Python scripts and small web services a team runs every day, and keep them working.",
    blurb="Files, arguments, JSON, CSV, logging and environment variables first, then URLs, status codes, "
          "headers, routes and cookies on a real server, then errors, tests and concurrency - plus the tickets "
          "a real job hands you.",
    after="Next: Databases, the Web (Python) Canvas track, and Bug bounty hunter (web).",
    chapters=(
        chapter(
            "Scripts that do real work",
            "Paths, arguments, files, JSON, folders, CSV, logs, environment variables, HTTP and asyncio.",
            wb("python", "342-351"),
            of("errors", "err-py-missing-file"),
            concepts("python", "py-packaging-imports"),
        ),
        chapter(
            "Web servers and HTTP",
            "URLs, status codes and headers, requests and routes, a JSON API, cookies, WSGI and templates.",
            wb("python", "352-361"),
            concepts("python", "web-http-fetch-caching", "py-web-apis"),
        ),
        chapter(
            "Code that holds up",
            "Logging and arguments, your own errors, tests, a database, security and running things at once.",
            wb("python", "logging-use", "argparse-use", "custom-error", "raise-from", "try-else-finally",
               "test-function", "sqlite-memory"),
            of("tickets", "shop-1", "shop-2", "shop-3"),
            concepts("python", "py-testing", "py-exceptions-context", "web-security-storage", "py-gil-concurrency"),
        ),
    ),
)
