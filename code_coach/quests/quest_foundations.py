"""Developer foundations: the tools and plumbing every programmer leans on, as Concepts cards.

Added 2026-12-19 when the user asked to learn "git, github, bash, linux, dns, apis, rest, rpc, graphql". Git and the
command line first (what you touch every day), then how machines find each other and talk. All seven topics live in
`concepts/bank_foundations.py`; the Interview basics Git topic comes first because the new Git cards start where it
stops.
"""

from code_coach.quests import Quest, chapter, concepts

ORDER = 12

QUEST = Quest(
    id="foundations",
    title="Developer foundations",
    goal="Know Git, GitHub, the shell, Linux, DNS and APIs well enough to explain them in an interview.",
    blurb="The tools and plumbing under every project: version control, the terminal, the operating system, "
          "and how programs find each other and talk (REST, RPC, GraphQL).",
    after="Next: use them for real. Keep a project on GitHub with a CI check, write one small bash script a week, "
          "run 'dig' on a few domains you use, and call a public REST or GraphQL API from a Python script.",
    chapters=(
        chapter(
            "Git and GitHub",
            "From commit and branch to recovering mistakes, then how a team works around a Git host.",
            concepts("python", "git-version-control", "git-practice", "github-collab"),
        ),
        chapter(
            "The shell and Linux",
            "Pipes, quoting, exit codes and scripts, then files, permissions, processes and services.",
            concepts("python", "bash-shell", "linux-basics"),
        ),
        chapter(
            "Networks and APIs",
            "How a name becomes an address, then the three ways programs talk: REST, RPC and GraphQL.",
            concepts("python", "dns", "apis-rest", "rpc-graphql"),
        ),
    ),
)
