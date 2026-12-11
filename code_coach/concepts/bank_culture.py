"""Culture: the people, stories, laws and in-jokes programmers are expected to recognise."""
from code_coach.concepts import Topic, _q

TOPICS = (
    Topic(
        id="cs-pioneers",
        name="Pioneers & People",
        blurb="The names that come up in every talk, textbook and argument, and what each one actually did.",
        order=900,
        group="Culture",
        questions=(
            _q(
                "Who was Ada Lovelace, and why is she called the first programmer?",
                "In 1843 she translated an article about Charles Babbage's proposed Analytical Engine and added "
                "notes three times longer than the article. One of them, Note G, laid out a step-by-step method for "
                "the machine to compute Bernoulli numbers, which is widely counted as the first published computer "
                "program. She also saw that such a machine could work on symbols, not only numbers. How much of the "
                "thinking was hers and how much Babbage's is still argued over.",
                "Why can't she have run that program?",
            ),
            _q(
                "What is a Turing machine, and why does it matter?",
                "It is a thought experiment from Alan Turing's 1936 paper: a head reading and writing symbols on an "
                "endless tape, following a small table of rules. It is simple on purpose. Anything we would "
                "recognise as computable can be done by one, so it became the standard definition of what a "
                "computer can do at all. Turing used it to show that some questions, like whether an arbitrary "
                "program will ever halt, can never be answered by any program.",
                "What is the halting problem, in one sentence?",
            ),
            _q(
                "What did Alan Turing do at Bletchley Park, and what are the Turing test and Turing Award?",
                "During the Second World War he worked at Bletchley Park on breaking German Enigma messages, "
                "helping design the electromechanical Bombe that built on earlier Polish work. In 1950 he "
                "proposed the imitation game, now called the Turing test: if a person chatting by text cannot tell "
                "the machine from a human, call it intelligent. The ACM Turing Award, the top prize in computing, "
                "is named for him.",
            ),
            _q(
                "What did Grace Hopper contribute to programming languages?",
                "She wrote one of the first compilers, the A-0 system, around 1952, at a time when many people "
                "believed computers could only do arithmetic, not translate symbols into machine code. Her "
                "FLOW-MATIC language, written in English-like words, was a major influence on COBOL, the business "
                "language still found in banks. She ended her career as a US Navy rear admiral and was famous for "
                "handing out a nanosecond of wire, about a foot long.",
                "What is the story of the moth in her logbook?",
            ),
            _q(
                "What is the von Neumann architecture?",
                "It is the design where instructions and data live in the same memory, and one processor fetches "
                "both and executes the instructions in turn. It comes from John von Neumann's 1945 First Draft of "
                "a Report on the EDVAC, built on ideas from the whole EDVAC team, including Eckert and Mauchly. "
                "Nearly every computer you use follows it. The cost is the von Neumann bottleneck: the processor "
                "and memory share one path, so memory speed limits the machine.",
            ),
            _q(
                "What did Claude Shannon give us?",
                "He gave us information theory. His 1948 paper, A Mathematical Theory of Communication, treated "
                "information as something you can measure, and it popularised the word bit as the unit. It "
                "defined entropy as the limit of lossless compression and showed how much data a noisy channel "
                "can carry. Ten years earlier, in his master's thesis, he showed that Boolean algebra could "
                "describe and simplify switching circuits, which is the base of digital design.",
            ),
            _q(
                "Why is Edsger Dijkstra remembered?",
                "He designed the shortest-path algorithm that carries his name, around 1956, and invented the "
                "semaphore for coordinating processes. In 1968 his letter on the go to statement, published under "
                "the title Go To Statement Considered Harmful, began the push toward structured programming. He "
                "won the Turing Award in 1972, and he was also known for sharp opinions, handwritten notes and a "
                "belief that programs should be proven correct, not just tested.",
                "Why did he argue against go to?",
            ),
            _q(
                "Who is Donald Knuth, and what are the reward cheques?",
                "He is a Stanford professor who has spent his career on The Art of Computer Programming, a "
                "multi-volume work whose first volume appeared in 1968. He also wrote the TeX typesetting system "
                "because he disliked how his own books looked, and won the Turing Award in 1974. He pays a "
                "reward, originally 2.56 dollars (one hexadecimal dollar), to anyone who finds an error in his "
                "books. Many people frame the cheque instead of cashing it.",
                "What does his famous quote about premature optimisation actually say?",
            ),
            _q(
                "What did Margaret Hamilton do for Apollo?",
                "She led the MIT team that wrote the onboard flight software for the Apollo guidance computer, "
                "and she is credited with popularising the term software engineering, to give the work the "
                "standing of other engineering. On Apollo 11's descent, alarms fired because the computer was "
                "overloaded by extra radar data. Her team's design dropped low-priority tasks and kept the "
                "important ones running, so the landing continued.",
            ),
            _q(
                "What did Ken Thompson and Dennis Ritchie build?",
                "At Bell Labs, from 1969, Thompson started Unix, and Ritchie created the C language, in "
                "about 1972, so Unix could be rewritten in something more portable than assembly. That "
                "combination is the ancestor of Linux, macOS, Android and nearly everything else, and Unix's "
                "ideas of small tools, text streams and pipes still shape how programmers work. They shared "
                "the 1983 Turing Award. Thompson later co-designed Go.",
            ),
            _q(
                "What did Tim Berners-Lee invent, and where?",
                "While working at CERN, he proposed a linked information system in 1989 and in 1990 built the "
                "first web browser and server on a NeXT computer. He designed the three core pieces: URLs to "
                "name things, HTTP to fetch them and HTML to describe pages. The web is not the internet, which "
                "already existed; it is one service running on top of it. CERN made the technology free to use "
                "in 1993.",
            ),
            _q(
                "What did Linus Torvalds create, and when?",
                "In 1991 he was a student in Finland when he announced a hobby operating system kernel, saying "
                "it would not be big and professional like GNU. That became Linux. In 2005, after the company "
                "behind the version control tool the kernel team used withdrew its free licence, he wrote Git "
                "himself, starting within days. Both are now everywhere, from phones to servers to every "
                "developer's laptop.",
            ),
        ),
    ),
    Topic(
        id="cs-folklore",
        name="Folklore, Jargon & In-Jokes",
        blurb="The words and jokes you will hear in any team, and the real stories hiding behind a few of them.",
        order=910,
        group="Culture",
        questions=(
            _q(
                "Where does hello world come from?",
                "Brian Kernighan used it in a Bell Labs tutorial for the B language in 1972, and it spread "
                "worldwide through The C Programming Language by Kernighan and Ritchie in 1978. It endures "
                "because it is the smallest program that proves your whole toolchain works: you can edit, "
                "compile, run and see output. Almost every language tutorial since has started the same way.",
                "Why do examples also use foo and bar as names?",
            ),
            _q(
                "Where do the example names foo and bar come from?",
                "They are metasyntactic variables, placeholder names for things whose real name does not "
                "matter. The exact origin is disputed, often linked to the old military slang FUBAR, though "
                "foo appears in earlier comics too. RFC 3092 is a joking write-up of the history. Others in "
                "the family are baz and qux, and many examples simply use them to keep the focus on the "
                "structure, not the names.",
            ),
            _q(
                "What is rubber duck debugging?",
                "You explain your code, line by line, out loud to a rubber duck, or any patient object. Having "
                "to put each assumption into words often reveals the bug before the duck says anything, because "
                "speaking forces you to check what you believed instead of what the code does. It was popularised "
                "by the 1999 book The Pragmatic Programmer, and a colleague works about as well but takes "
                "more of their time.",
            ),
            _q(
                "What is yak shaving?",
                "It is a chain of small chores, each required for the one before, until you are doing something "
                "that seems unrelated to your actual goal. You wanted to fix a bug, but that needed a library "
                "upgrade, which needed a new compiler, which needed a new operating system. The phrase came from "
                "the MIT AI Lab and was popularised by an episode of Ren and Stimpy. It is a useful warning to "
                "ask whether the detour is really necessary.",
            ),
            _q(
                "What is bikeshedding?",
                "It is spending the most debate on trivial matters, because everybody feels able to have an "
                "opinion about them. It comes from C. Northcote Parkinson's law of triviality, from 1957: a "
                "committee approving a nuclear reactor rushes it through but argues for ages about the bike "
                "shed. Poul-Henning Kamp brought it to programmers in a 1999 FreeBSD mailing list reply. "
                "Colours, names and formatting are the classic bike sheds.",
            ),
            _q(
                "What is cargo cult programming?",
                "It means copying code, patterns or rituals without understanding why they work, in the hope "
                "that the result will follow. The phrase borrows from Richard Feynman's 1974 Caltech speech on "
                "cargo cult science, which described islanders who built imitation airstrips after the Second "
                "World War, hoping planes would land. The programmer's version is pasting a line from Stack "
                "Overflow and leaving it in because removing it seems risky.",
            ),
            _q(
                "What is a heisenbug?",
                "It is a bug that seems to vanish or change when you try to observe it. Adding a print "
                "statement, running under a debugger or building in debug mode alters the timing or memory "
                "layout enough to hide the problem. Usual causes are race conditions, uninitialised memory and "
                "optimiser differences. It is named, loosely, after Heisenberg's uncertainty principle. The "
                "opposite is the bohrbug, which is solid and repeats every time.",
            ),
            _q(
                "What does it works on my machine mean, and why is it a joke?",
                "It is what a developer says when the code runs for them but fails somewhere else, so it "
                "points straight at a hidden difference: a library version, an environment variable, a path, a "
                "database or a timezone. The standard punchline is that then we will ship your machine. The "
                "genuine answer was containers like Docker, plus lockfiles and continuous integration, which "
                "make the environment part of the code.",
            ),
            _q(
                "What is technical debt, and who coined the phrase?",
                "Ward Cunningham used it in 1992 to explain why shipping an imperfect first version can be "
                "sensible, like borrowing money. You get the product sooner, but you pay interest every time "
                "the weak design slows later changes, and you must eventually pay it back by refactoring. "
                "Cunningham has said he meant code that reflects an earlier, incomplete understanding of "
                "the problem, not code that was sloppy to begin with.",
                "How do magic numbers and spaghetti code add to that debt?",
            ),
            _q(
                "What do RTFM and PEBKAC mean, and what is the two hard things joke?",
                "RTFM is Read The Manual, with a rude word in the middle, and PEBKAC is Problem Exists Between "
                "Keyboard And Chair, meaning the user. The joke is Phil Karlton's: there are only two hard "
                "things in computer science, cache invalidation and naming things. Later versions add an "
                "off-by-one error as a third, placed to make the list count wrong. The joke is funny because "
                "everyone has met all three.",
            ),
            _q(
                "What is the tabs versus spaces debate?",
                "It is a long-running disagreement about whether to indent with tab characters or a fixed number "
                "of spaces. Tabs let each reader choose their own display width, and spaces look identical "
                "everywhere. Python's style guide recommends spaces, Go's formatter uses tabs, and the sitcom "
                "Silicon Valley made it a plot. The real lesson is to let a formatter decide so the team stops "
                "arguing.",
            ),
            _q(
                "What is an Easter egg in software?",
                "It is a hidden feature, joke or message placed by the developers, found only by entering a "
                "special sequence. The name comes from a 1979 Atari 2600 game, Adventure, in which Warren "
                "Robinett hid a secret room with his own name, because Atari did not credit programmers. "
                "Atari later found it and left it in, calling it an Easter egg after the holiday egg hunt.",
            ),
        ),
    ),
    Topic(
        id="cs-laws",
        name="Laws & Principles",
        blurb="The named rules of thumb people quote in meetings, with who said them and what they really claim.",
        order=920,
        group="Culture",
        questions=(
            _q(
                "What is Moore's law, and is it a law?",
                "In 1965 Gordon Moore, later a co-founder of Intel, observed that the number of components on a "
                "chip was doubling every year, and in 1975 he revised that to roughly every two years. It is an "
                "industry trend and a target, not physics. Clock speeds stopped climbing around 2005 when heat "
                "became the limit, so chips got more cores instead, and that is why programmers must now "
                "think about parallelism.",
                "What was Dennard scaling?",
            ),
            _q(
                "What is Conway's law?",
                "Melvin Conway wrote in 1967 that organisations design systems that mirror their own "
                "communication structure. Four teams building a compiler will produce a four-pass compiler. "
                "The same reasoning explains why a service architecture often matches the org chart. "
                "Teams sometimes use it deliberately, shaping teams to get the architecture they want, "
                "which people call the inverse Conway manoeuvre.",
                "How would you apply it when splitting a monolith?",
            ),
            _q(
                "What is Brooks's law, and what is The Mythical Man-Month?",
                "Fred Brooks said that adding people to a late software project makes it later. New people "
                "need training from existing ones, and the number of communication paths grows roughly with "
                "the square of the team size. It is from his 1975 book The Mythical Man-Month, written after "
                "managing IBM's OS/360. Another line is that nine women cannot make a baby in one month.",
                "What was his follow-up essay, No Silver Bullet, about?",
            ),
            _q(
                "What are Hofstadter's law and the 90-90 rule about estimating?",
                "Hofstadter's law, from Douglas Hofstadter's 1979 book Godel, Escher, Bach, says it always takes "
                "longer than you expect, even when you take into account Hofstadter's law. The 90-90 rule, "
                "credited to Tom Cargill at Bell Labs, says the first 90 percent of the code takes the "
                "first 90 percent of the time and the remaining 10 percent takes the other 90 percent. "
                "Both are jokes about optimistic estimates.",
            ),
            _q(
                "What is Goodhart's law?",
                "It says that when a measure becomes a target, it stops being a good measure. The wording is "
                "anthropologist Marilyn Strathern's summary of an economist's observation, Charles Goodhart. "
                "If you reward lines of code you will get bloat, if you reward bugs closed you get tiny "
                "tickets, and if you demand a coverage percentage you get tests that assert nothing. People "
                "optimise the number, not the thing it stood for.",
            ),
            _q(
                "What is Postel's law, and what is the criticism of it?",
                "Jon Postel wrote in an early TCP specification: be conservative in what you send and liberal "
                "in what you accept. It made the early internet robust, because systems tolerated each "
                "other's mistakes. The criticism is that being forgiving locks the mistakes in. Browsers "
                "accepted sloppy HTML, so sloppy HTML spread, and lenient parsers have also been a source of "
                "security holes.",
            ),
            _q(
                "What is Linus's law?",
                "Given enough eyeballs, all bugs are shallow. Eric Raymond named it after Linus Torvalds in his "
                "essay The Cathedral and the Bazaar, to argue that open code gets bugs found and fixed faster "
                "because many people read it. The idea is helpful but not a guarantee. Heartbleed sat in "
                "widely used OpenSSL for about two years, since having many users is not the same thing "
                "as having many careful reviewers.",
            ),
            _q(
                "What is Murphy's law, and what does it mean for engineers?",
                "Anything that can go wrong will go wrong. The usual story traces it to Edward Murphy at "
                "Edwards Air Force Base in 1949, after a rocket sled test where sensors were wired in "
                "backwards, though the exact origin is murky. Engineers take it as a design instruction: if a "
                "part can be fitted the wrong way, someone will, so make the wrong way impossible or "
                "obvious. Defensive code and input validation grow from it.",
            ),
            _q(
                "What do KISS, DRY and YAGNI each tell you?",
                "KISS, keep it simple, is credited to Kelly Johnson of Lockheed, who wanted jets an average "
                "mechanic could repair in the field. DRY, from The Pragmatic Programmer, says every piece of "
                "knowledge should have one authoritative home in a system. YAGNI, you are not going to need "
                "it, comes from Extreme Programming and says to build only what is needed now, not what you "
                "guess will be needed.",
                "When does too much DRY cause harm?",
            ),
            _q(
                "What is worse is better?",
                "It is a 1989 essay by Richard Gabriel contrasting two styles. The MIT approach prizes "
                "correctness and completeness, even at the cost of a complex implementation. The New Jersey "
                "approach, associated with Unix and C, prizes simplicity of implementation, even if the "
                "interface is a little rough. Gabriel noted that the simpler, rougher system often wins "
                "because it ships sooner and spreads faster.",
            ),
            _q(
                "What did Knuth mean by premature optimisation is the root of all evil?",
                "The line is from his 1974 paper on structured programming. The full thought is that "
                "programmers waste time worrying about speed in places that do not matter, and that we should "
                "forget small efficiencies, say about 97 percent of the time. The remaining 3 percent is "
                "where optimising matters, and you find it by measuring with a profiler, not by guessing.",
            ),
            _q(
                "What is Gall's law?",
                "John Gall wrote, in his 1975 book Systemantics, that a complex system that works is invariably "
                "found to have evolved from a simple system that worked. The corollary is that a complex "
                "system designed from scratch never works and cannot be patched into working. Programmers use "
                "it as an argument for starting with a small system that does one thing, then growing it, "
                "instead of a big-bang rewrite.",
            ),
        ),
    ),
    Topic(
        id="famous-bugs",
        name="Famous Bugs & Outages",
        blurb="Twelve real failures, what each one cost, and the one lesson worth taking from it.",
        order=930,
        group="Culture",
        questions=(
            _q(
                "What was the Harvard Mark II moth?",
                "On 9 September 1947 operators of the Harvard Mark II found a moth stuck in a relay, removed "
                "it, and taped it into the logbook with the note first actual case of bug being found. It is "
                "often told as the origin of the word bug, but engineers had called faults bugs since at "
                "least the 1870s, and the logbook joke only works because the word was already in use. The "
                "page is kept at the Smithsonian.",
            ),
            _q(
                "What went wrong with the Therac-25?",
                "It was a radiation therapy machine, and between 1985 and 1987 at least six patients received "
                "massive overdoses, and several died. A race condition in the software let a fast operator "
                "edit the settings in a way that left the beam in the wrong mode. The makers had also removed "
                "the hardware interlocks of earlier models, trusting the software. The lesson is never to "
                "make software the only safety.",
                "Why were the hardware interlocks removed?",
            ),
            _q(
                "What happened to Ariane 5 flight 501?",
                "On 4 June 1996 the rocket veered off course and self-destructed about 37 seconds after "
                "launch. Code reused from Ariane 4 converted a 64-bit floating-point value, a measure of "
                "horizontal velocity, to a 16-bit integer. Ariane 5 flew faster, so it overflowed, and the "
                "guidance computers shut down. The lesson is that reused code carries the assumptions of the "
                "system it was written for.",
                "How would a test have caught this before launch?",
            ),
            _q(
                "What happened to the Mars Climate Orbiter?",
                "In 1999 NASA lost the spacecraft as it arrived at Mars. Software from Lockheed Martin reported "
                "thruster impulse in pound-force seconds, while the navigation team's software expected "
                "newton-seconds. Small errors piled up over months and the probe passed too low and was "
                "lost. The lesson is to make units explicit, in names or types, and to test the interfaces "
                "between teams.",
            ),
            _q(
                "What was the Y2K problem, and was it a hoax?",
                "Many old programs stored years as two digits to save space, so 2000 could look like 1900 and "
                "break date maths in billing, banking and control systems. It was not a hoax. Years of costly "
                "work fixed the code before midnight on 1 January 2000, which is why little went wrong. The "
                "lesson is that a shortcut in storage can become a deadline decades later.",
            ),
            _q(
                "What is the year 2038 problem?",
                "Many systems store time as a signed 32-bit count of seconds since 1 January 1970. That runs "
                "out at 03:14:07 UTC on 19 January 2038, then wraps to a negative number, which reads as "
                "1901. The fix is a 64-bit time value, now standard on modern systems, but embedded devices "
                "and old file formats will need attention. It is Y2K again with a known date.",
            ),
            _q(
                "What happened to Knight Capital in 2012?",
                "On 1 August 2012, a trading firm deployed new software by hand to its servers and missed one "
                "of eight. That server still had old, dead code, and a reused flag woke it up, so it sent "
                "millions of unintended orders. In about 45 minutes Knight lost roughly 440 million dollars "
                "and was soon sold. Lessons: automate deployments, delete dead code and have a kill switch.",
                "What does it say about manual deployments?",
            ),
            _q(
                "What was Heartbleed?",
                "In April 2014 a flaw was disclosed in OpenSSL's heartbeat feature. A client could claim a "
                "payload longer than it really sent, and the server missed a bounds check and replied with "
                "up to 64 kilobytes of its own memory, which might contain passwords or private keys. The "
                "code was in a library securing much of the web. The lessons are bounds checks, memory-safe "
                "languages and funding critical open source.",
                "Why did no one notice for two years?",
            ),
            _q(
                "What was the left-pad incident?",
                "In March 2016 a developer, Azer Koculu, removed his packages from npm after a dispute over a "
                "name, including left-pad, an 11-line function that pads strings. Thousands of builds broke "
                "because major projects depended on it indirectly. npm restored it and tightened its rules "
                "on removing packages. The lesson is that every dependency, however small, is a risk "
                "you should pin, vendor or understand.",
            ),
            _q(
                "What was the Pentium FDIV bug?",
                "In 1994 mathematician Thomas Nicely found that some Intel Pentium chips returned slightly "
                "wrong results for certain floating-point divisions. Missing entries in a lookup table "
                "used by the division algorithm were the cause. Errors were rare and appeared far down the "
                "decimals, but Intel at first resisted, then offered replacements, at a cost of about 475 "
                "million dollars. The lesson is to test tables exhaustively and be honest quickly.",
                "What would exhaustive testing of the table have looked like?",
            ),
            _q(
                "What was the Patriot missile clock drift?",
                "In February 1991, in Dhahran, a Patriot battery failed to intercept a Scud missile that hit "
                "barracks and killed 28 American soldiers. The system counted time in tenths of a second in "
                "limited fixed-point, and 0.1 cannot be stored exactly in binary. After about 100 hours "
                "of uptime the error was around a third of a second, enough to look in the wrong place. "
                "The lesson is that tiny rounding errors accumulate.",
                "How would you store time to avoid this drift?",
            ),
            _q(
                "What happened in the CrowdStrike outage of July 2024?",
                "On 19 July 2024 a faulty content update for CrowdStrike's Falcon security sensor was pushed to "
                "Windows machines. The sensor ran in the kernel and read memory out of bounds when it "
                "parsed the file, so each machine crashed and kept crashing on boot. Roughly 8.5 million "
                "devices were affected, including airlines and hospitals. The lessons are staged "
                "rollouts, careful validation of data files and caution with kernel code.",
                "What is a staged rollout?",
            ),
        ),
    ),
    Topic(
        id="open-source-culture",
        name="Open Source & Internet Culture",
        blurb="Licences, forges, forums and the shared history that make up the programmer community.",
        order=940,
        group="Culture",
        questions=(
            _q(
                "What is the difference between free software and open source?",
                "Both mean you can see and change the code, but they stress different things. Free software, "
                "the Free Software Foundation's idea, is about freedom, free as in speech, not as in beer. "
                "Open source was a name chosen in 1998 after Netscape released its browser code, to pitch the "
                "same practice to businesses on practical merits. The licences mostly overlap, but the "
                "reasons, and the arguments, differ.",
            ),
            _q(
                "Who is Richard Stallman, and what is GNU?",
                "In 1983 Stallman announced the GNU project, a free Unix-compatible operating system, and "
                "the name is a recursive joke: GNU's Not Unix. He founded the Free Software Foundation in 1985 "
                "and wrote Emacs and the GCC compiler. GNU had almost everything except a working kernel, "
                "and Linux supplied that, which is why he insists on calling the combined system GNU/Linux.",
                "Why does the Linux kernel itself use the GPL?",
            ),
            _q(
                "What is the difference between the GPL and the MIT licence?",
                "The MIT licence is permissive: do almost anything, including making it closed source, as "
                "long as you keep the copyright notice. The GPL is copyleft: if you distribute a work "
                "based on GPL code, you must also release your version under the GPL with its source. That "
                "keeps improvements free, but some companies avoid it for that reason. This is a summary, "
                "not legal advice.",
                "What is the AGPL for?",
            ),
            _q(
                "What is The Cathedral and the Bazaar?",
                "It is Eric Raymond's 1997 essay comparing two ways to build software. The cathedral is "
                "careful work by a small group, released only when finished. The bazaar, which he saw in "
                "Linux, releases early and often and lets a crowd of volunteers test and contribute. It "
                "gave us the line about eyeballs and bugs, and influenced Netscape's decision to release "
                "its browser source.",
                "Where does the line about eyeballs and bugs come from?",
            ),
            _q(
                "What is a Linux distribution?",
                "Linux is only the kernel. A distribution bundles it with the other parts you need to use a "
                "computer, such as GNU tools, a shell, a desktop and a package manager, with a policy for "
                "updates. Debian, from 1993, is an old and influential one, and Ubuntu is built on it. Red "
                "Hat and Arch are others. They differ mostly in packaging, release pace and philosophy.",
            ),
            _q(
                "What are GitHub and the pull request?",
                "GitHub, founded in 2008, hosts Git repositories and adds a social layer on top. A pull "
                "request is the central idea: you fork a project, make a change on a branch, and ask the "
                "owner to pull it in, with discussion and review attached to the proposal. It made "
                "contributing to a stranger's project routine. Microsoft bought GitHub in 2018.",
            ),
            _q(
                "What is Stack Overflow, and why is it part of programmer culture?",
                "It is a question-and-answer site launched in 2008 by Jeff Atwood and Joel Spolsky, where "
                "votes decide which answers rise to the top. For years it was the place programmers went to "
                "get unstuck, so copying from it became a running joke, and its strict handling of duplicate "
                "or poorly asked questions became a reputation for sternness. Its answers still turn "
                "up in search results daily.",
            ),
            _q(
                "Why is xkcd part of programmer culture?",
                "It is a webcomic by Randall Munroe, drawn with stick figures since 2005 and full of "
                "maths, science and computing jokes. Strips most programmers know include Bobby Tables, "
                "about SQL injection, the one about 14 competing standards that becomes 15, and the "
                "dependency diagram where the whole modern stack rests on one thankless project. Sending "
                "a relevant xkcd is a shared reflex.",
            ),
            _q(
                "What is Hacker News?",
                "It is a link-sharing and discussion site run by the start-up investor Y Combinator, started by "
                "Paul Graham in 2007. Readers vote stories up, and the front page is closely watched by "
                "programmers and founders. Posts starting with Show HN share your own project. It is known "
                "for detailed, sometimes pedantic comment threads, and a link on its front page can "
                "flood a small server with traffic.",
            ),
            _q(
                "What is a hackathon?",
                "It is an event, usually lasting a day or two, where people form teams and build a working "
                "prototype from scratch, often around a theme or a sponsor's tools. The word, a mix of hack "
                "and marathon, dates from the late 1990s. They are good for meeting people, learning fast and "
                "trying odd ideas, but the code is rarely kept, since sleep-deprived demo code is rarely "
                "production code.",
            ),
            _q(
                "What did hacker originally mean, and what is the Jargon File?",
                "Among 1950s MIT model-railroad and computing clubs, a hacker was someone who enjoyed clever, "
                "playful technical solutions, not a criminal. People who break into systems are better called "
                "crackers, though the media meaning stuck. The Jargon File, a dictionary of hacker slang "
                "begun in the 1970s and later maintained by Eric Raymond, records the original sense and "
                "much of the folklore.",
            ),
            _q(
                "What is a code of conduct, and why do open source maintainers burn out?",
                "A code of conduct sets out how contributors must behave, so projects can deal with harassment; "
                "the Contributor Covenant, from 2014, is widely used. Maintainers often work unpaid while "
                "thousands of companies depend on their code, facing demands, abuse and constant "
                "issues. Burnout is a real security risk: the 2024 xz backdoor attempt exploited a tired "
                "sole maintainer who accepted help from a stranger.",
            ),
        ),
    ),
)
