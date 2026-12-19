"""Developer foundations: Git and GitHub past the basics, the shell, Linux, DNS, and the ways programs talk (REST, RPC,
gRPC, GraphQL).

Added 2026-12-19 when the user listed what they wanted to learn: "git, github, bash, linux, dns, apis, rest, rpc,
graphql". The Interview basics topic `git-version-control` already covers commits, branches, merge vs rebase, fetch vs
pull and pull requests, and `web-http-fetch-caching` covers HTTP methods, status codes and caching, so these topics
start where those stop. Written for this app from general knowledge; nothing is copied from books or courses.
"""
from code_coach.concepts import Topic, _q

CLI = "Git & the command line"
NET = "Networks & APIs"

TOPICS = (
    Topic(
        id="git-practice",
        name="Git in Practice",
        blurb="The everyday Git past commit and push: HEAD, stash, history editing, recovery and finding bugs.",
        order=1200,
        group=CLI,
        questions=(
            _q(
                "What is HEAD in Git?",
                "HEAD is Git's pointer to what you have checked out right now. Normally it points at a branch name, "
                "and the branch points at a commit, so a new commit moves the branch forward and HEAD comes with it. "
                "Commands like 'git diff HEAD' or 'HEAD~2' (two commits back) use it as the starting point.",
                "What does 'detached HEAD' mean?",
            ),
            _q(
                "What does 'detached HEAD' mean, and is it dangerous?",
                "HEAD points straight at a commit instead of at a branch, which happens when you check out a commit "
                "hash or a tag. You can look around and even commit, but no branch remembers those new commits, so "
                "they become hard to find once you switch away. Make a branch with 'git switch -c name' to keep "
                "them.",
            ),
            _q(
                "What does git stash do?",
                "It takes your uncommitted changes, saves them on a stack, and gives you a clean working folder, so "
                "you can switch branches or pull without committing half-finished work. 'git stash pop' brings the "
                "latest set back and removes it from the stack; 'git stash list' shows what is saved.",
            ),
            _q(
                "What is git cherry-pick for?",
                "It copies the changes of one existing commit onto the branch you are on, as a new commit with a new "
                "hash. The usual use is taking a single fix from one branch to another, such as a bug fix from main "
                "onto a release branch, without merging everything else that branch contains.",
            ),
            _q(
                "How can git reflog save you after a mistake?",
                "The reflog is a local diary of every place HEAD and your branches have pointed, including commits "
                "that no branch reaches any more after a bad reset or rebase. Find the entry from before the mistake "
                "in 'git reflog' and reset or branch to it. Entries expire after a few months, and it only exists in "
                "your own clone.",
            ),
            _q(
                "What is the difference between a fast-forward merge and a merge commit?",
                "If the branch you merge into has no new commits of its own, Git can simply move its pointer forward "
                "to the other branch's tip: a fast-forward, with no new commit. If both sides have new commits, Git "
                "makes a merge commit with two parents that joins the histories. '--no-ff' forces a merge commit even "
                "when a fast-forward was possible.",
            ),
            _q(
                "What is an interactive rebase used for?",
                "'git rebase -i' lets you rewrite a run of your own commits before sharing them: reorder them, "
                "squash several into one, reword messages or drop one. It creates new commits with new hashes, so it "
                "is for history that only you have; rewriting commits others already pulled forces everyone to "
                "untangle the difference.",
            ),
            _q(
                "Why is force-pushing risky, and what is the safer form?",
                "A force push replaces the remote branch with yours, throwing away any commits on the remote that "
                "you do not have, such as a teammate's work pushed a minute ago. '--force-with-lease' only "
                "overwrites if the remote is still where you last saw it, so it refuses instead of silently "
                "deleting someone else's commits.",
            ),
            _q(
                "What does git bisect do?",
                "It finds the commit that introduced a bug by binary search. You mark one commit good and one bad, "
                "Git checks out the middle, you test and mark it, and it halves the range each time; a thousand "
                "commits take about ten steps. 'git bisect run' can automate it with a script that exits 0 for good "
                "and non-zero for bad.",
            ),
            _q(
                "What is a tag, and how is it different from a branch?",
                "A tag is a fixed name for one commit, usually a release such as v1.2.0, and it never moves. A "
                "branch name moves forward with every commit made on it. Annotated tags also store a message, author "
                "and date, and can be signed; tags are not pushed unless you push them explicitly.",
            ),
            _q(
                "What does git commit --amend do?",
                "It replaces the last commit with a new one that includes whatever is staged and, optionally, a new "
                "message. It is handy for a forgotten file or a typo in the message. Like a rebase it changes the "
                "commit's hash, so amend only commits you have not pushed, or be ready to force-push with a lease.",
            ),
            _q(
                "What does Git actually store when you commit?",
                "Snapshots, not diffs. Each file's content is stored as a blob, each folder as a tree listing blobs "
                "and trees, and a commit records the top tree, its parent commits, the author and the message. Every "
                "object is named by a hash of its content, which is why the same file in two commits is stored once "
                "and why history cannot be changed without changing hashes.",
            ),
        ),
    ),
    Topic(
        id="github-collab",
        name="GitHub and Collaboration",
        blurb="Forks, reviews, CI, protected branches and keys: how a team works together around a Git host.",
        order=1210,
        group=CLI,
        questions=(
            _q(
                "What is the difference between Git and GitHub?",
                "Git is the version control program that runs on your machine and keeps history in a repository. "
                "GitHub is a hosting service built around Git that adds a website, pull requests, issues, reviews, "
                "automation and permissions. GitLab, Bitbucket and Codeberg offer similar services; your Git history "
                "works the same with any of them.",
            ),
            _q(
                "What is the difference between a fork and a clone?",
                "A clone is a full copy of a repository on your own machine. A fork is a copy of someone's repository "
                "under your account on the host, which you can push to without permission on the original. The open "
                "source pattern is to fork, clone your fork, push a branch to it, and open a pull request back to the "
                "original.",
            ),
            _q(
                "What should a good pull request description contain?",
                "What changed and why, how it was tested, and anything the reviewer should look at closely or "
                "decide. Link the issue it closes, keep the change focused on one thing, and include screenshots for "
                "visual changes. A small, well-described pull request is reviewed faster and more carefully than a "
                "large one.",
            ),
            _q(
                "What are the three ways GitHub can merge a pull request?",
                "A merge commit keeps every commit and joins them with a merge commit. Squash and merge combines the "
                "whole branch into one new commit on the target, giving a tidy history. Rebase and merge replays each "
                "commit onto the target with no merge commit. Teams pick one so the main branch's history reads "
                "consistently.",
            ),
            _q(
                "What is continuous integration, and how does GitHub Actions provide it?",
                "Continuous integration means every push or pull request is built and tested automatically, so "
                "breakage is caught before merging. GitHub Actions runs workflows written in YAML files under "
                ".github/workflows on events such as push or pull_request, and shows a pass or fail check on the pull "
                "request.",
            ),
            _q(
                "What are branch protection rules?",
                "Settings on a branch, usually main, that block direct pushes and require conditions before a merge: "
                "passing checks, a number of approving reviews, an up-to-date branch or signed commits. They turn "
                "team agreements into rules the host enforces, so nobody merges untested code by accident.",
            ),
            _q(
                "Should you connect to GitHub with SSH or HTTPS?",
                "Both work. SSH uses a key pair: you keep the private key and add the public key to your account, and "
                "pushes need no password. HTTPS uses a personal access token or a credential helper instead of your "
                "password. SSH is convenient on your own machine; HTTPS passes through networks that block SSH's port.",
            ),
            _q(
                "Why is committing a secret to a repository so serious, even if you delete it next commit?",
                "The secret stays in history, so anyone who clones the repository can find it in an older commit, "
                "and public repositories are scanned by bots within minutes. The only real fix is to revoke and "
                "replace the key; rewriting history is a cleanup step afterwards. Leaked keys in public repositories "
                "are a classic bug bounty finding.",
            ),
            _q(
                "What are GitHub issues and labels used for?",
                "Issues track bugs, feature requests and tasks, each with a discussion thread, an assignee and links "
                "to the pull requests that fix it. Labels sort them, such as bug, good first issue or needs review, "
                "so a project can be filtered. Writing 'Fixes #12' in a pull request closes issue 12 when it merges.",
            ),
            _q(
                "How should you respond to code review comments?",
                "Assume good intent, answer each comment by changing the code or explaining why not, and push the "
                "changes as new commits so the reviewer sees what moved. Ask when a comment is unclear. Review is "
                "about the code, not the person, on both sides; a thank-you for a catch costs nothing.",
            ),
            _q(
                "What is a draft pull request?",
                "A pull request marked as not ready for review. It lets you share work in progress, run the CI checks "
                "and ask early questions without signalling that it should be merged. When it is ready you mark it "
                "ready for review, which notifies the reviewers.",
            ),
            _q(
                "What do a README and a LICENSE file do for a repository?",
                "The README is the front page: what the project is, how to install and run it, and how to "
                "contribute. The LICENSE says what others may legally do with the code; without one, the default is "
                "that nobody else has permission to use, copy or change it, even if it is public.",
            ),
        ),
    ),
    Topic(
        id="bash-shell",
        name="Bash and the Shell",
        blurb="Pipes, redirection, exit codes, quoting and scripts: making the terminal do the repetitive work.",
        order=1220,
        group=CLI,
        questions=(
            _q(
                "What is the difference between a terminal and a shell?",
                "The terminal is the window that shows text and takes your keystrokes. The shell is the program "
                "running inside it that reads your commands, runs programs and prints their results; bash and zsh "
                "are common shells. You can run different shells in the same terminal.",
            ),
            _q(
                "What is the PATH variable for?",
                "An environment variable holding a colon-separated list of folders. When you type a command name "
                "without a slash, the shell looks in those folders in order and runs the first match. 'which name' "
                "shows which file would run; a tool that installs fine but says 'command not found' is usually in a "
                "folder missing from PATH.",
            ),
            _q(
                "What does a pipe do?",
                "The | symbol connects the output of one program to the input of the next, so small tools combine "
                "into a larger one: 'cat access.log | grep 404 | sort | uniq -c' counts repeated lines of 404 errors. "
                "Each program runs at the same time, passing text along as it goes.",
            ),
            _q(
                "What do >, >> and 2>&1 mean?",
                "'>' sends a command's normal output to a file, replacing it; '>>' appends to the end instead. "
                "Programs have a separate error stream, number 2, and '2>&1' sends it to wherever the normal output, "
                "number 1, is going. 'cmd > out.txt 2>&1' captures both in one file.",
            ),
            _q(
                "What is an exit code, and how do && and || use it?",
                "Every program ends with a number: 0 means success and anything else means failure. 'a && b' runs b "
                "only if a succeeded; 'a || b' runs b only if a failed. 'echo $?' prints the last command's exit "
                "code, and scripts use these codes to decide what to do next.",
            ),
            _q(
                "Why do quotes matter in bash?",
                "Without quotes the shell splits a variable's value on spaces and expands wildcards in it, so a file "
                "called 'my notes.txt' becomes two arguments. Double quotes keep the value as one piece but still "
                "expand $variables; single quotes keep everything exactly as written. Quote variables by default: "
                "\"$file\".",
            ),
            _q(
                "What is the difference between a shell variable and an environment variable?",
                "A shell variable, set with name=value and no spaces, exists only in the current shell. 'export name' "
                "makes it an environment variable, which is copied to every program the shell starts. Programs read "
                "configuration such as API tokens or proxy settings from their environment.",
            ),
            _q(
                "How do you turn a list of commands into a script you can run?",
                "Put the commands in a file whose first line is a shebang such as '#!/usr/bin/env bash', which tells "
                "the system which interpreter runs it. Make it executable with 'chmod +x script.sh' and run it as "
                "'./script.sh'. The ./ is needed because the current folder is usually not in PATH.",
            ),
            _q(
                "What does set -euo pipefail do at the top of a script?",
                "It makes a bash script stop early instead of carrying on after a problem: -e exits when a command "
                "fails, -u treats an unset variable as an error rather than an empty string, and pipefail makes a "
                "pipeline fail if any part fails, not just the last. It turns silent mistakes into visible ones.",
            ),
            _q(
                "What is command substitution?",
                "'$(command)' runs the command and puts its output in place, so 'today=$(date +%F)' stores the date "
                "in a variable and 'echo \"Files: $(ls | wc -l)\"' prints a count. It is how a script uses one "
                "program's answer as part of another command.",
            ),
            _q(
                "What does a wildcard like *.txt do, and who expands it?",
                "The shell, not the program, replaces '*.txt' with every matching file name in the folder before the "
                "command runs; '?' matches one character. The program only ever sees the list of names. If nothing "
                "matches, bash passes the pattern through unchanged, which is a common source of confusing errors.",
            ),
            _q(
                "How do you find out how a command works without searching online?",
                "'man command' opens its manual page, 'command --help' usually prints a short summary of options, "
                "and 'type command' says whether it is a program, a shell builtin or an alias. Builtins such as cd "
                "are documented with 'help cd'.",
            ),
        ),
    ),
    Topic(
        id="linux-basics",
        name="Linux Fundamentals",
        blurb="Files and folders, permissions, users, processes, services and logs on a Linux system.",
        order=1230,
        group=CLI,
        questions=(
            _q(
                "What is the difference between the Linux kernel and the rest of the system?",
                "The kernel is the core program that manages the hardware, memory, processes and files, and that "
                "every other program asks for those things through system calls. Everything else you use, the shell, "
                "the desktop, the package manager and the tools, runs on top of it as ordinary programs, which is "
                "why distributions can share one kernel and look completely different.",
            ),
            _q(
                "What lives in /etc, /home, /var, /usr and /tmp?",
                "/etc holds system-wide configuration files, /home holds each user's own folder, /var holds data "
                "that changes such as logs and caches, /usr holds installed programs and libraries, and /tmp holds "
                "temporary files that may be cleared at reboot. Everything hangs off a single root folder, /, rather "
                "than drive letters.",
            ),
            _q(
                "How do Linux file permissions work?",
                "Each file has an owner, a group, and three sets of permissions: for the owner, the group and "
                "everyone else, each a mix of read, write and execute. 'ls -l' shows them as rwxr-xr--. For a "
                "folder, execute means you may enter it. 'chmod' changes permissions and 'chown' changes the owner.",
            ),
            _q(
                "What does chmod 755 mean?",
                "Each digit is a sum of read 4, write 2 and execute 1, for owner, group and others in that order. "
                "7 is rwx, 5 is r-x, so 755 lets the owner do everything and everyone else read and run it, the usual "
                "setting for scripts and programs. 644 (rw-r--r--) is the usual setting for ordinary files.",
            ),
            _q(
                "What are root and sudo?",
                "Root is the administrator account, which may do anything on the system. sudo runs a single command "
                "as root after checking that your user is allowed to, usually by asking for your own password. "
                "Working as your normal user and using sudo only when needed limits the damage of a mistake or a "
                "bad script.",
            ),
            _q(
                "How do you see and stop running programs?",
                "'ps aux' lists every process with its id (PID), and 'top' or 'htop' shows them live, sorted by CPU "
                "or memory. 'kill PID' sends a polite request to stop (SIGTERM), which a program can handle to "
                "clean up; 'kill -9 PID' sends SIGKILL, which ends it immediately with no chance to tidy up.",
            ),
            _q(
                "What is systemd, and what does systemctl do?",
                "systemd is the first program most Linux systems start, and it starts and supervises everything "
                "else, including background services. 'systemctl status name' shows whether a service is running, "
                "'start', 'stop' and 'restart' control it, and 'enable' makes it start at boot. 'journalctl -u name' "
                "shows its logs.",
            ),
            _q(
                "What does 'everything is a file' mean in Linux?",
                "Many things that are not documents are still reached through the file system with the same open, "
                "read and write operations: devices under /dev, information about processes under /proc, and pipes. "
                "That is why ordinary tools like cat and grep can read system information, such as "
                "'cat /proc/cpuinfo'.",
            ),
            _q(
                "What is the difference between a symbolic link and a hard link?",
                "A symbolic link is a small file that holds a path to another file, like a shortcut; if the target is "
                "deleted, the link breaks. A hard link is a second name for the same file data, so the data stays "
                "until every name is removed. 'ln -s target name' makes a symbolic link, the common kind.",
            ),
            _q(
                "What is SSH used for?",
                "SSH, the secure shell, opens an encrypted terminal session on another machine over the network, "
                "and can also copy files (scp, rsync over SSH) and tunnel other connections. It is how servers are "
                "managed. Logging in with a key pair instead of a password is both safer and more convenient.",
            ),
            _q(
                "How do you see which programs are listening on network ports?",
                "'ss -tlnp' lists listening TCP sockets with their port numbers and, with sudo, the program that "
                "owns each one. It answers questions like 'what is already using port 8080?' and 'is my server "
                "listening only on 127.0.0.1 or on every address?', which matters because anything on 0.0.0.0 can "
                "be reached from the network.",
            ),
            _q(
                "What is a package manager, and why use one instead of downloading installers?",
                "A package manager installs software from a trusted repository, resolves the libraries it needs, "
                "and updates or removes everything cleanly later: pacman on Arch, apt on Debian and Ubuntu, dnf on "
                "Fedora. Downloading random installers skips the signature checks and leaves files nothing will "
                "update.",
            ),
        ),
    ),
    Topic(
        id="dns",
        name="DNS",
        blurb="How names become addresses: resolvers, record types, caching, and the security problems around it.",
        order=1240,
        group=NET,
        questions=(
            _q(
                "What is DNS, in one sentence or two?",
                "The Domain Name System turns names people can remember, like example.com, into the IP addresses "
                "computers connect to, and holds other facts about a domain such as where its mail goes. It is a "
                "distributed database: no single server knows every name, and each domain's owner controls its own "
                "records.",
            ),
            _q(
                "What happens when your computer looks up a name it has never seen?",
                "It asks a recursive resolver, usually run by your network or a public service. If the resolver has "
                "no cached answer, it asks a root server, which points to the servers for the top-level domain such "
                "as .com, which point to the domain's authoritative servers, which give the answer. The resolver "
                "caches it and returns it to you.",
            ),
            _q(
                "What are A, AAAA and CNAME records?",
                "An A record maps a name to an IPv4 address, and an AAAA record maps it to an IPv6 address. A CNAME "
                "says this name is an alias for another name, and the lookup continues there; www.example.com is "
                "often a CNAME pointing at a hosting provider's name.",
            ),
            _q(
                "What are MX, TXT and NS records for?",
                "MX records name the mail servers that accept email for the domain, with priorities. TXT records "
                "hold free text, used for proving domain ownership and for email security policies such as SPF and "
                "DMARC. NS records name the authoritative name servers for the domain or a delegated subdomain.",
            ),
            _q(
                "What is a TTL in DNS, and why do changes not appear everywhere at once?",
                "Every record has a time to live in seconds, telling resolvers how long they may cache it. Until "
                "cached copies expire, some users still get the old answer, which is what people call propagation. "
                "Lowering the TTL a day before a planned change makes the switch quicker.",
            ),
            _q(
                "Why can't you put a CNAME at the root of a domain?",
                "A CNAME means 'this name has no records of its own; look over there', but the root of a domain must "
                "have its own NS and SOA records, so a CNAME there would contradict them. DNS providers offer "
                "workarounds, often called ALIAS or flattening, that resolve the target themselves and answer with "
                "plain A records.",
            ),
            _q(
                "What does the hosts file do?",
                "/etc/hosts on Linux and macOS, and a similar file on Windows, maps names to addresses locally and "
                "is usually checked before DNS. It is handy for pointing a name at a test server or 127.0.0.1 on your "
                "own machine. Malware sometimes edits it to redirect sites, so it is worth knowing to look there.",
            ),
            _q(
                "How do you look up DNS records from the command line?",
                "'dig example.com' asks for A records and shows the full answer with TTLs; 'dig example.com MX' asks "
                "for a type; 'dig +short' prints just the values; 'dig @1.1.1.1 name' asks a specific resolver. "
                "'nslookup' and 'host' are simpler alternatives that are installed almost everywhere.",
            ),
            _q(
                "What is a subdomain takeover?",
                "A subdomain still has a DNS record, often a CNAME, pointing at a third-party service, but the "
                "account or resource there was deleted. Anyone who claims that name on the service then controls "
                "content on the company's subdomain. Hunters look for CNAMEs pointing at unclaimed cloud and hosting "
                "resources; programs often rate it High.",
            ),
            _q(
                "What is reverse DNS?",
                "A lookup in the other direction, from an IP address to a name, using PTR records kept under a "
                "special domain (in-addr.arpa for IPv4). Whoever controls the address block sets them, not the "
                "domain owner. Mail servers check that a sender's address has a sensible reverse name.",
            ),
            _q(
                "What are DNS over HTTPS and DNS over TLS for?",
                "Classic DNS travels unencrypted, so anyone on the network path can read which names you look up and "
                "even forge answers. DNS over HTTPS and DNS over TLS encrypt the conversation with the resolver. "
                "They hide lookups from the local network, though the resolver itself still sees them.",
            ),
            _q(
                "Why is it said that 'it's always DNS' when something breaks?",
                "Almost every connection starts with a name lookup, so a wrong record, an expired domain, a slow "
                "resolver or a stale cache can make an otherwise healthy service unreachable, and the error rarely "
                "says 'DNS'. When something works by IP address but not by name, or for some users and not others, "
                "check DNS first.",
            ),
        ),
    ),
    Topic(
        id="apis-rest",
        name="APIs and REST",
        blurb="What an API is, how REST APIs are shaped, and how they handle identity, versions and limits.",
        order=1250,
        group=NET,
        questions=(
            _q(
                "What is an API, in plain words?",
                "An application programming interface is the agreed way one program asks another for data or "
                "actions, without knowing how the other works inside. A web API is usually reached over HTTP and "
                "answers in JSON; a library's API is the functions it exposes. The contract is what matters: inputs, "
                "outputs and errors.",
            ),
            _q(
                "What makes an API RESTful?",
                "REST models an API as resources with addresses, such as /users/42, acted on with standard HTTP "
                "methods: GET to read, POST to create, PUT or PATCH to change, DELETE to remove. Each request carries "
                "everything needed to handle it (it is stateless), and responses use status codes and can say "
                "whether they may be cached.",
            ),
            _q(
                "How should REST URLs be named?",
                "With nouns for resources and the method for the verb: GET /orders/7 rather than /getOrder?id=7. "
                "Collections are plural, items sit under them, and nesting shows ownership, as in /users/42/orders. "
                "Filters, sorting and paging go in the query string, such as ?status=open&limit=20.",
            ),
            _q(
                "What is the difference between PUT and PATCH?",
                "PUT replaces the whole resource with the body you send, so fields you leave out are cleared or "
                "reset; sending the same PUT twice gives the same result. PATCH changes only the fields you send. "
                "Many APIs use PATCH for edits because clients rarely want to resend the whole object.",
            ),
            _q(
                "What is the difference between a 401 and a 403 response?",
                "401 Unauthorized really means unauthenticated: the server does not know who you are, so log in or "
                "send a valid token. 403 Forbidden means it knows who you are and you are not allowed. A 404 is "
                "sometimes returned instead of 403 to avoid revealing that a private resource exists.",
            ),
            _q(
                "How do APIs know who is calling?",
                "Commonly with an API key sent in a header, a bearer token such as a JWT obtained by logging in, or "
                "a session cookie for browser apps. OAuth is the standard way to let a third-party app act for a "
                "user without giving it the password: the user approves, and the app receives a limited, revocable "
                "token.",
            ),
            _q(
                "What is broken object level authorization, and why is it the top API risk?",
                "The API checks that you are logged in but not that the object you asked for is yours, so changing "
                "an id in /api/invoices/1001 shows someone else's invoice. It is the API form of IDOR. Every endpoint "
                "that takes an id must check ownership on the server, which is why OWASP's API list puts it first.",
            ),
            _q(
                "How are APIs versioned, and why?",
                "So existing clients keep working when the API changes in a breaking way. Common styles are a version "
                "in the path (/v2/orders), in a header, or in the media type. Adding optional fields is usually safe; "
                "removing or renaming fields, or changing their meaning, needs a new version.",
            ),
            _q(
                "What is rate limiting, and how does an API signal it?",
                "A cap on how many requests a client may make in a period, protecting the service from overload and "
                "abuse such as password guessing. When it is exceeded the API answers 429 Too Many Requests, often "
                "with a Retry-After header saying when to try again. Good clients back off and retry later.",
            ),
            _q(
                "What is an OpenAPI document?",
                "A machine-readable description of a REST API, in YAML or JSON: every path, method, parameter, "
                "request body, response and error. Tools turn it into interactive documentation, often shown as "
                "Swagger UI, and into client code. For a security tester, a published spec is a complete map of the "
                "API surface.",
            ),
            _q(
                "What is a webhook?",
                "An API call in reverse: instead of your program asking a service again and again whether something "
                "happened, the service sends an HTTP request to a URL you gave it when the event occurs, such as a "
                "payment succeeding. The receiver should verify a signature on the request, since anyone could call "
                "that URL.",
            ),
            _q(
                "Why should an API return the same error shape every time?",
                "So clients can handle errors with one piece of code: a status code plus a consistent JSON body with "
                "a machine-readable code and a human message. Error responses should never include stack traces, SQL "
                "or internal hostnames, which help attackers and confuse users.",
            ),
        ),
    ),
    Topic(
        id="rpc-graphql",
        name="RPC, gRPC and GraphQL",
        blurb="The other ways programs talk: remote procedure calls, gRPC with protocol buffers, and GraphQL queries.",
        order=1260,
        group=NET,
        questions=(
            _q(
                "What is RPC (a remote procedure call)?",
                "A remote procedure call makes calling code on another machine look like calling a local function: "
                "you call getUser(42), and a library packs the arguments, sends them over the network, and unpacks "
                "the result. The API is a set of actions, rather than REST's resources acted on with HTTP methods.",
                "What does an RPC call hide that can still go wrong?",
            ),
            _q(
                "How does RPC differ from REST in practice?",
                "REST is built around resources and HTTP's methods, status codes and caching, and is easy to explore "
                "with a browser or curl. RPC is built around named operations with typed inputs and outputs, which "
                "fits internal services calling each other. Many public APIs are REST; many internal ones are RPC.",
            ),
            _q(
                "What is gRPC, and where is it used?",
                "An RPC framework that describes services and messages in .proto files, generates client and server "
                "code in many languages from them, and sends compact binary messages over HTTP/2. It supports "
                "streaming in either or both directions and is popular between backend services; browsers need a "
                "proxy or gRPC-Web to call it.",
            ),
            _q(
                "What are protocol buffers?",
                "Google's format for structured data: you declare message types with numbered, typed fields in a "
                ".proto file, and generated code turns them into compact bytes and back. It is smaller and faster to "
                "parse than JSON, and new fields can be added without breaking old readers, as long as field numbers "
                "are never reused.",
            ),
            _q(
                "What is JSON-RPC?",
                "A very small RPC protocol in JSON: a request names a method, gives params and an id, and the "
                "response returns a result or an error with the same id. It works over HTTP, WebSockets or anything "
                "else. Many blockchain node APIs and the Language Server Protocol used by code editors are built on "
                "it.",
            ),
            _q(
                "What is GraphQL?",
                "A query language for APIs where the client asks for exactly the fields it wants, across related "
                "objects, in one request to a single endpoint, and gets JSON in the same shape back. A typed schema "
                "describes every object and field the server offers. It was created at Facebook and is now an open "
                "specification.",
            ),
            _q(
                "What are queries, mutations and subscriptions in GraphQL?",
                "Queries read data, mutations change it and return the result, and subscriptions keep a connection "
                "open so the server can push updates when something changes, usually over WebSockets. All three are "
                "written in the same language against the same schema.",
            ),
            _q(
                "What problems of REST does GraphQL try to solve?",
                "Over-fetching, where an endpoint returns many fields you do not need, and under-fetching, where "
                "building one screen takes several round trips to different endpoints. With GraphQL the client "
                "describes the whole shape it needs. The cost is more work on the server and harder HTTP caching, "
                "since most requests are POSTs to one URL.",
            ),
            _q(
                "What is a resolver, and how does GraphQL end up with N+1 queries?",
                "A resolver is the function that fetches one field's value. Asking for 50 posts and each post's "
                "author can call the author resolver 50 times, one database query each, on top of the query for the "
                "posts. Batching tools such as DataLoader collect those calls and fetch all the authors in one query.",
            ),
            _q(
                "What is GraphQL introspection, and why do security testers care?",
                "Introspection lets a client ask the server for its whole schema: every type, field, argument and "
                "mutation. It powers tooling, but on a production API it hands testers a complete map, including "
                "admin-only fields that the app's front end never shows. Many teams turn it off in production, "
                "though field suggestions in error messages can still leak names.",
            ),
            _q(
                "How can a GraphQL query be used to overload a server, and how is that prevented?",
                "Deeply nested queries, such as friends of friends of friends, or many aliased copies of an "
                "expensive field in one request, can make a single request do enormous work. Servers limit query "
                "depth and complexity, cap aliases and batch sizes, set timeouts, and rate limit by cost rather than "
                "by request count.",
            ),
            _q(
                "Why does a GraphQL API often answer 200 OK even when something failed?",
                "A GraphQL response can be partly successful, so errors are reported in an errors list inside a "
                "normal JSON body next to whatever data could be returned, and the HTTP status is usually 200. "
                "Clients and monitoring must read the errors field rather than trusting the status code alone.",
            ),
        ),
    ),
)
