"""Bug bounty craft: the parts of the job that are not finding the bug.

Added 2026-12-18 beside the Web Lab's second set of challenges, when the user asked how to take bug bounty from
practice to doing it professionally (on Omarchy, an Arch Linux setup). The Web Lab teaches the bugs; these cards are
the rules, the report, the method and the workstation. Written for this app from general, public knowledge of how
bounty programs work - no course or platform text is copied. Facts that change (platform names, tool names) are
named only where they are long-established.
"""
from code_coach.concepts import Topic, _q

TOPICS = (
    Topic(
        id="bb-rules",
        name="Scope, Rules and Disclosure",
        blurb="What you are allowed to test, how to stay legal, and how a finding becomes public.",
        order=1100,
        group="Security",
        questions=(
            _q(
                "What is a bug bounty program?",
                "A standing offer from an organisation: find security bugs in the things it lists, report them "
                "privately under its rules, and it may pay you. Most run on a platform such as HackerOne, "
                "Bugcrowd, Intigriti or YesWeHack, which handles reports and payments. The policy page sets out "
                "what is in scope, what is not, how to test and what each severity pays.",
            ),
            _q(
                "What is the difference between a bug bounty program and a vulnerability disclosure program?",
                "A vulnerability disclosure program (VDP) gives you a safe, official way to report a bug, but "
                "promises no money; thanks, points or a hall-of-fame listing are usual. A bounty program pays. "
                "VDPs are a good place to start: there is less competition, and valid reports still build the "
                "reputation that gets you invited to private, paying programs.",
            ),
            _q(
                "What does 'in scope' mean, and why does it matter so much?",
                "Scope is the list of targets the program allows you to test, often as exact domains, wildcards "
                "like *.example.com, apps or API hosts. Anything not listed is out of scope, even if it belongs to "
                "the same company. Testing out of scope can get a report closed, your account banned, and it "
                "removes the legal permission that the program's policy gives you.",
                "A subdomain you found is not listed under a wildcard's exclusions. Is it safe to test?",
            ),
            _q(
                "What is safe harbor in a bounty policy?",
                "A promise in the policy that the organisation will not take legal action against research done in "
                "good faith within the rules, and will treat it as authorised. It is the reason bounty hunting is "
                "lawful at all. It only covers what the policy allows: going out of scope, touching other users' "
                "data or breaking the testing rules can put you outside it.",
            ),
            _q(
                "Why must you never test on websites without permission, even to report a bug?",
                "Probing a system you have no authorisation for can be a crime in many countries, whatever your "
                "intent, and the owner cannot tell a curious researcher from an attacker. Without a program or "
                "written permission there is no safe harbor. Practise on your own machines, deliberately vulnerable "
                "labs like this app's Web Lab, and CTFs built for it.",
            ),
            _q(
                "What kinds of testing do programs commonly forbid?",
                "Denial of service and anything that degrades the service, social engineering of staff, physical "
                "attacks, spam, automated scanning at high request rates, and accessing or changing other real "
                "users' data. Many also exclude reports of missing best-practice headers or self-XSS. The policy "
                "lists its own exclusions, and they differ, so read them for every program.",
            ),
            _q(
                "How should you handle real user data you stumble on while testing?",
                "Stop as soon as you have proved access, do not download, keep or share more than the minimum "
                "needed to show the bug, and say so in the report. Use your own test accounts to show impact "
                "wherever you can, so the proof involves no one else. Mishandling real data can void the program's "
                "safe harbor even when the bug is real.",
            ),
            _q(
                "What is coordinated disclosure?",
                "Reporting a bug privately, giving the owner time to fix it, and only then making it public, if the "
                "program allows that at all. On bounty platforms, public disclosure happens when both sides agree; "
                "never publish a finding on your own. The point is that users are protected before attackers learn "
                "the details.",
            ),
            _q(
                "What is a duplicate, and why do so many beginner reports end up as one?",
                "A duplicate is a report of a bug someone else already reported; usually only the first reporter "
                "is paid. Beginners tend to test the most obvious pages of the most popular programs with the same "
                "tools as everyone else. Newer programs, newly added scope, less visited features and careful "
                "reading of business logic are where fewer people have looked.",
            ),
            _q(
                "Why do programs ask for your own test accounts and sometimes a special header or email?",
                "So they can tell your traffic from a real attack and from other users. Many programs ask you to "
                "sign up with your platform alias email or to add a header naming you. Following that makes your "
                "testing identifiable, keeps you inside the rules, and helps the triage team reproduce what you "
                "did.",
            ),
        ),
    ),
    Topic(
        id="bb-reports",
        name="Writing a Report That Gets Paid",
        blurb="How a finding is written up, rated and argued: the half of the job that decides the payout.",
        order=1110,
        group="Security",
        questions=(
            _q(
                "What are the parts of a good vulnerability report?",
                "A specific title naming the bug and where it is, a one-paragraph summary, exact steps to "
                "reproduce from a fresh start, the proof (requests, responses, screenshots or a short video), the "
                "impact in plain words, and a suggested fix. Someone who has never seen the app should be able to "
                "follow the steps and see the bug in a few minutes.",
                "What makes a report title good or bad?",
            ),
            _q(
                "Why does the impact section matter more than the bug's name?",
                "Programs pay for what an attacker could actually do, not for the class of bug. 'Reflected XSS on "
                "the search page' says little; 'an attacker's link runs script as the victim on the account page, "
                "which can change their email and take over the account' says what is at stake. Show the strongest "
                "impact you can prove safely, and do not claim more than you showed.",
            ),
            _q(
                "What is a proof of concept, and how far should it go?",
                "A minimal, harmless demonstration that the bug is real: an alert showing the page's domain for "
                "XSS, reading your own second account's data for an IDOR, a hostname rather than live keys for "
                "SSRF. It should prove the impact without causing it. Going further than needed, such as using "
                "leaked credentials, can break the rules and harm users.",
            ),
            _q(
                "What is CVSS and how is it used in bounty reports?",
                "The Common Vulnerability Scoring System gives a bug a score from 0 to 10 from its traits: how it is "
                "reached (network or local), how hard it is, what privileges and user action it needs, and its "
                "effect on confidentiality, integrity and availability. Platforms often use it to suggest a "
                "severity of Low, Medium, High or Critical, but each program has the final word.",
            ),
            _q(
                "What happens in triage after you submit a report?",
                "The step after you submit: a triage analyst, from the platform or the company, reads the report, "
                "reproduces it, checks whether it is in scope and not a duplicate, and sets a severity. A clear, "
                "reproducible report moves through triage fast. If they cannot reproduce it they will ask, so answer "
                "with exact details rather than repeating the claim.",
            ),
            _q(
                "Why should the steps to reproduce start from a clean state?",
                "Because the reader does not have your browser, cookies or accounts. Steps that silently rely on "
                "something you set up earlier fail for them, and an unreproducible report stalls or is closed. Say "
                "which accounts to create, which role each has, and every request in order; copy raw HTTP requests "
                "where it helps.",
            ),
            _q(
                "What is a bug chain, and why do hunters build them?",
                "Two or more small issues used together for a bigger impact: an open redirect that lets an OAuth "
                "flow send a login token to an attacker, or a self-XSS combined with a login CSRF. Each alone may be "
                "out of scope or low severity; chained, they can be High. Report the chain as one finding and show "
                "every link.",
            ),
            _q(
                "How should you respond if you disagree with the severity a program sets?",
                "Politely, once, with new evidence: a stronger proof of impact, a comparison with the program's own "
                "severity table, or a scenario they may have missed. Arguing without new facts rarely changes the "
                "outcome and costs goodwill with a team you may report to again. Platforms offer mediation for real "
                "disputes.",
            ),
            _q(
                "Why does a suggested fix help a report?",
                "It shows you understand the root cause, not just the symptom, and it saves the developers time, "
                "which programs notice. Point at the cause: parameterise this query, check ownership on this "
                "endpoint, escape output in this template. Keep it short; the decision is theirs.",
            ),
            _q(
                "What should never go in a report?",
                "Other users' personal data beyond what proves the point, live secrets you found (describe or "
                "partly redact them), threats or demands for payment, and claims you did not demonstrate. Asking "
                "for money before reporting can be treated as extortion. Keep the tone factual and the evidence "
                "minimal.",
            ),
        ),
    ),
    Topic(
        id="bb-method",
        name="Recon and Methodology",
        blurb="How hunters choose a target, map it and decide where to look.",
        order=1120,
        group="Security",
        questions=(
            _q(
                "What is reconnaissance in bug bounty?",
                "Mapping what a target has before attacking any of it: its subdomains, live hosts, URLs, "
                "parameters, JavaScript files, API routes and the technology behind them. Good recon finds the "
                "forgotten corners, such as an old API version or a staging host in scope, where bugs are more "
                "likely and fewer hunters have looked.",
            ),
            _q(
                "What is the difference between passive and active recon?",
                "Passive recon gathers information without touching the target: certificate transparency logs, "
                "search engines, public archives of old URLs, code shared online. Active recon sends traffic to "
                "the target: resolving hosts, probing which are live, crawling and fuzzing paths. Active recon is "
                "testing, so it must stay inside scope and the program's rate limits.",
            ),
            _q(
                "How can certificate transparency logs reveal subdomains?",
                "Certificate authorities publish the publicly trusted TLS certificates they issue to public, append-only logs. A "
                "certificate lists the hostnames it covers, so searching the logs for a domain shows subdomains the "
                "company never linked anywhere, including internal-sounding ones. Tools for subdomain discovery read "
                "these logs among other sources.",
            ),
            _q(
                "What does an intercepting proxy do, and why is it the hunter's main tool?",
                "It sits between your browser and the site, showing every request and response and letting you "
                "pause, edit and resend them. That is how you see hidden parameters, change ids, replay a request "
                "with another account's cookie or test how the server handles odd input. Burp Suite and Caido are "
                "the common choices; both have free editions.",
            ),
            _q(
                "Why test with two accounts?",
                "Access-control bugs are about one user reaching another's data or actions, and you can only prove "
                "that safely between accounts you own. Do every action as user A, then replay the same requests "
                "with user B's session, or with none at all. Anything that still works is an IDOR or a missing "
                "authorisation check.",
            ),
            _q(
                "What is fuzzing in web testing?",
                "Sending many generated inputs to see which behave differently: paths from a wordlist to find "
                "hidden pages, parameter names to find ones the server reads, or values to find errors. A "
                "difference in status code, length or timing is the signal to look closer. Keep the rate low and "
                "within scope, since fuzzing is heavy traffic.",
            ),
            _q(
                "Why do hunters read a site's JavaScript files?",
                "Front-end code lists the API routes the app can call, including ones behind feature flags that no "
                "page uses yet, and sometimes keys, internal hostnames or admin paths. Pretty-printing a minified "
                "bundle and searching it for paths, 'api', 'token' and 'admin' is a fast way to find attack "
                "surface the visible pages do not show.",
            ),
            _q(
                "What is the value of going deep on one program instead of wide across many?",
                "Learning one application well means you understand its roles, data and business rules, which is "
                "where logic bugs and access-control bugs hide, and you notice when new features ship. Spreading "
                "thin across many programs mostly finds the shallow bugs everyone else finds first. Many "
                "successful hunters keep a few programs they know very well.",
            ),
            _q(
                "Why keep notes while hunting?",
                "Recon output, requests you tried, odd behaviour and dead ends pile up fast, and a bug often appears "
                "weeks later when a new feature meets something you noted earlier. Notes also make reports quick to "
                "write and let you prove the timeline if a duplicate is disputed. A folder per program with a "
                "plain-text log is enough.",
            ),
            _q(
                "Why are automated scanners rarely enough to earn bounties?",
                "Everyone runs the same scanners, so what they find on a popular program is usually reported within "
                "hours, and their findings are often low impact or false positives. Scanners cannot understand that "
                "a discount should apply once or that a user should not see another's invoice. Automation is for "
                "recon and triage; the paid bugs usually need a person reading the app.",
            ),
        ),
    ),
    Topic(
        id="bb-linux",
        name="Linux for Hunters (Omarchy and Arch)",
        blurb="The shell and system skills a hunting workstation needs, with Arch-based Omarchy as the example.",
        order=1130,
        group="Security",
        questions=(
            _q(
                "What is Omarchy?",
                "An opinionated desktop setup built on Arch Linux, made by David Heinemeier Hansson, with the "
                "Hyprland tiling window manager and a preselected set of apps and themes. Underneath it is Arch, so "
                "Arch's package manager, its wiki and its packages all apply. It is not a security distribution: "
                "the hunting tools are things you install yourself.",
            ),
            _q(
                "How do you install software on an Arch-based system like Omarchy?",
                "The official repositories are used through pacman: 'sudo pacman -S package' installs, 'pacman "
                "-Syu' updates everything. The Arch User Repository (AUR) holds community build scripts, installed "
                "with a helper such as yay or paru; read an AUR script before building it, since anyone can upload "
                "one. Go tools are often installed with 'go install' into your own folder instead.",
            ),
            _q(
                "Why does a hunter need to be comfortable in the terminal?",
                "Recon and testing tools are mostly command-line programs whose output is fed from one to the next: "
                "a list of subdomains into a live-host checker, its results into a crawler, and so on. Pipes, "
                "redirection to files, grep, sort and uniq let you shape that output without writing a program. "
                "Scripting the boring steps leaves time for the manual testing that finds bugs.",
            ),
            _q(
                "What does curl let you do that a browser cannot easily do?",
                "Send exactly the request you write: any method, any header including Host, any body, with no "
                "cookies or JavaScript added behind your back. '-i' shows the response headers, '-H' adds a header, "
                "'-d' sends a body and '-x' routes through your intercepting proxy. It is also how you turn a "
                "finding into a one-line reproduction for a report.",
            ),
            _q(
                "What is jq and why is it useful for web testing?",
                "A command-line tool that reads JSON and picks out or reshapes parts of it, for example "
                "'curl -s URL | jq .items[].id' to list every id an API returned. Modern web apps speak JSON, so "
                "being able to filter API responses in the terminal makes it quick to spot fields like role or "
                "owner that are worth tampering with.",
            ),
            _q(
                "Why keep hunting tools and data organised by program on your machine?",
                "Each program has its own scope, accounts and notes, and mixing them makes it easy to test the "
                "wrong target or leak one company's data into another's report. A folder per program with its "
                "scope file, recon output and notes keeps the boundaries clear, and makes it simple to delete "
                "everything when a program ends.",
            ),
            _q(
                "How should you keep a hunting machine secure?",
                "Update it often, since Arch is rolling and fixes arrive continuously, and do not run unknown "
                "scripts or downloaded tools as root. Keep program credentials and API keys in a password manager "
                "or encrypted store rather than plain files, and be careful about which services listen on the "
                "network: anything bound to all addresses is reachable by others on your network.",
            ),
            _q(
                "Why do many hunters run test tools inside containers or virtual machines?",
                "Isolation: a tool or a downloaded exploit runs where it cannot touch your real files, and a broken "
                "environment is thrown away and rebuilt in minutes. It also keeps each tool's dependencies from "
                "clashing. Containers share the host's kernel, so they are lighter but less isolated than a full "
                "virtual machine.",
            ),
            _q(
                "What is the point of routing your browser through a local proxy, and what must you remember?",
                "The intercepting proxy listens on a local port, such as 127.0.0.1:8080, and the browser is told to "
                "send traffic there so every request can be read and changed. To see HTTPS you install the proxy's "
                "own certificate authority in a browser profile used only for testing. Never trust it in your "
                "everyday browser, which would let the proxy read all your traffic.",
            ),
            _q(
                "Why is Python a good first scripting language for bug bounty?",
                "It is readable, ships with an HTTP client and JSON parser in the standard library, and most "
                "security tooling and examples use it. A dozen lines can log in, replay a request across a range of "
                "ids, or try a list of codes, which is exactly the repetitive work manual testing produces. Bash is "
                "for gluing tools together; Python is for logic.",
            ),
        ),
    ),
)
