"""Versions & history: where each language came from, who made it, and which version brought which feature."""

from __future__ import annotations

from code_coach.concepts import Topic, _q

_G = "Versions & history"

_PYTHON = Topic(
    id="history-python",
    name="Python's History",
    blurb="Guido, a Christmas project, Monty Python, Python 2 versus 3, and which version brought which feature.",
    order=710,
    group=_G,
    questions=(
        _q(
            "Who created Python, where, and when?",
            "Guido van Rossum, a Dutch programmer working at CWI, the research institute in Amsterdam. He started "
            "writing it over the Christmas holidays of 1989 as a hobby project, wanting a successor to the teaching "
            "language ABC that was easy to read but better at everyday scripting. The first public release, 0.9.0, "
            "came in early 1991, and version 1.0 followed in 1994.",
            "What was Python meant to fix about ABC?",
        ),
        _q(
            "Where does the name Python come from?",
            "It is named after the British comedy group Monty Python, not the snake. Guido was reading the scripts "
            "of Monty Python's Flying Circus while he wrote the first version and wanted a name that was short, "
            "unique and a little mysterious. That is why the docs are full of spam and eggs instead of foo and bar.",
        ),
        _q(
            "What does BDFL mean, and how did Python's leadership change in 2018?",
            "BDFL is Benevolent Dictator For Life, the title the community gave Guido for having the final say on "
            "the language. In July 2018, after a heated debate over the walrus operator, he announced he was "
            "stepping down from that role. The community replaced it with a five-person elected steering council, "
            "and the first council took office in early 2019.",
            "How does a language change get approved today?",
        ),
        _q(
            "Why did Python 3 break compatibility with Python 2, and when did Python 2 end?",
            "Python 3.0 came out in December 2008 to fix long-standing design mistakes that could not be fixed "
            "without breaking code: text became Unicode by default, print became a function, and dividing two ints "
            "with a slash gives a float. The cost was a very slow migration. Python 2.7 officially reached end of "
            "life on January 1, 2020.",
            "Which one of those changes broke the most old code?",
        ),
        _q(
            "Which big features arrived in the Python 2.x line?",
            "List comprehensions came in Python 2.0, released in 2000, along with a cycle-detecting garbage "
            "collector. Generators and the yield keyword arrived in 2.2 and were on by default from 2.3. The with "
            "statement for context managers came in 2.5, though it needed a future import until 2.6 made it "
            "standard.",
        ),
        _q(
            "What changed about print in Python 3.0?",
            "In Python 2, print was a statement, written without brackets, as in print x. Python 3.0 turned it "
            "into an ordinary built-in function, so you write print(x). That let it take keyword arguments such as "
            "sep, end and file, and it fit the rule that a language should have as few special statements as it "
            "can get away with.",
        ),
        _q(
            "Which version added f-strings?",
            "Python 3.6, released in December 2016, through PEP 498. An f-string is a string with an f in front, "
            "such as f\"{name} is {age}\", and any expression in the braces is evaluated in place. They replaced "
            "most uses of the older percent formatting and str.format, and they are faster because they are "
            "compiled into the code instead of looked up at runtime.",
            "What did people use before 3.6?",
        ),
        _q(
            "When did dictionaries become ordered?",
            "CPython 3.6 happened to keep insertion order as an implementation detail of its new compact dict "
            "layout. Python 3.7 made it a guarantee of the language itself, so every implementation must do it. "
            "Before that, you needed collections.OrderedDict when order mattered, and you could not rely on the "
            "order a plain dict gave you.",
        ),
        _q(
            "What did Python 3.8 add, and why was it controversial?",
            "Python 3.8 added assignment expressions, the walrus operator :=, which assigns a value and uses it in "
            "the same expression, as in while (line := f.readline()). The argument over PEP 572 got so heated "
            "that Guido stepped down as BDFL soon after. The same release also added positional-only parameters "
            "with a slash.",
        ),
        _q(
            "Which version added the match statement?",
            "Python 3.10, in 2021, through PEP 634 and its companions. Structural pattern matching looks like a "
            "switch from other languages, but it can also take apart sequences, dicts and class instances and "
            "bind names while it matches. It uses the soft keywords match and case, so older code with variables "
            "of those names still works.",
            "How is it different from a C switch?",
        ),
        _q(
            "What was the big change in Python 3.11?",
            "Speed. Python 3.11, released in 2022, was around 25 percent faster than 3.10 on average, thanks to "
            "the Faster CPython project: a specializing adaptive interpreter that rewrites hot bytecode for the "
            "types it actually sees, and cheaper function calls. It also made error tracebacks point at the exact "
            "part of the line that failed.",
        ),
        _q(
            "What is the Zen of Python, and how does the PEP process fit in?",
            "The Zen of Python is a list of 19 guiding sayings written by Tim Peters in 1999, such as Readability "
            "counts and Explicit is better than implicit. It is PEP 20, and you can read it by typing import this. "
            "A PEP is a Python Enhancement Proposal, the written design document every language change goes "
            "through before it is accepted.",
        ),
    ),
)

_JAVASCRIPT = Topic(
    id="history-javascript",
    name="JavaScript's History",
    blurb="Ten days at Netscape, ECMAScript, the ES6 leap, yearly releases, and the TC39 process.",
    order=720,
    group=_G,
    questions=(
        _q(
            "Who created JavaScript, and how fast?",
            "Brendan Eich, an engineer at Netscape, built the first version in May 1995. The common story is that "
            "he made the working prototype in about ten days. Netscape wanted a small scripting language for "
            "web designers to make pages interactive, and it borrowed function ideas from Scheme and object ideas "
            "from Self, wrapped in a Java-like syntax.",
            "Which parts did it borrow from which language?",
        ),
        _q(
            "What was JavaScript called before it was JavaScript?",
            "It began as Mocha, was shipped in beta as LiveScript, and was renamed JavaScript in December 1995. "
            "The rename was a marketing deal: Netscape was adding support for Sun's Java in its browser and wanted "
            "the new scripting language to ride on Java's fame. The two languages are otherwise unrelated.",
        ),
        _q(
            "Why is the standard called ECMAScript?",
            "Netscape handed the language to the standards body Ecma International in 1996, and the specification "
            "ECMA-262 was first published in 1997. JavaScript was a trademark, so the standard needed a neutral "
            "name, and ECMAScript was chosen. JavaScript is the common name for the language, and ECMAScript is "
            "the name of its specification.",
        ),
        _q(
            "What was special about ES3?",
            "ECMAScript 3, published in 1999, added regular expressions, try and catch, and better string "
            "handling. It became the version every browser could be trusted to run, and it stayed the baseline "
            "for about ten years, because the next big version took so long to arrive.",
        ),
        _q(
            "What happened to ES4?",
            "ES4 was an ambitious redesign with classes, static types, modules and more, worked on from about "
            "2000 to 2008. The committee could not agree, with Microsoft and Yahoo among those opposed, and in "
            "2008 it was abandoned. A smaller set of ideas was kept as ES3.1, which became ES5, and the rest "
            "were reused later in ES2015.",
            "Why did the browser makers disagree so much?",
        ),
        _q(
            "What did ES5 bring in 2009?",
            "ES5 added strict mode with use strict, the built-in JSON object, array methods such as forEach, map "
            "and filter, Object.keys and Object.create, and getters and setters. It was the practical modern "
            "baseline for years, and it is the version old-browser builds are usually compiled down to.",
        ),
        _q(
            "Why was ES2015, also called ES6, such a big deal?",
            "It was the largest update in the language's history. ES2015 added let and const, arrow functions, "
            "classes, template literals, destructuring, default parameters, spread and rest, promises, "
            "generators, Map and Set, symbols, and a real module system with import and export.",
            "Which of those removed the need for var?",
        ),
        _q(
            "How often does JavaScript get a new version now?",
            "Once a year. After the long gap before ES2015, the committee switched to a yearly release in June, "
            "named by year, so we have ES2016, ES2017 and so on. Features ship when they are ready, in small "
            "batches, instead of waiting for a giant version. ES2016 itself was tiny: the exponent operator and "
            "Array.prototype.includes.",
        ),
        _q(
            "When did async and await arrive?",
            "ES2017. Async functions and the await keyword sit on top of the promises that ES2015 introduced, and "
            "they let asynchronous code read from top to bottom like synchronous code. Top-level await in modules "
            "followed later, in ES2022.",
        ),
        _q(
            "Who created Node.js and when?",
            "Ryan Dahl, who introduced it in 2009. He took Google's V8 engine out of the browser and wrapped it "
            "in an event loop with non-blocking input and output, so JavaScript could run servers. The package "
            "manager npm followed in 2010. It is the reason JavaScript became a language for the whole stack.",
            "What was Dahl unhappy with in other servers?",
        ),
        _q(
            "What is TC39, and who sits on it?",
            "TC39 is the technical committee of Ecma that evolves ECMAScript. Its members are mostly browser "
            "makers, companies and independent delegates, and it meets regularly to review proposals. It decides "
            "what becomes part of the language, working by consensus.",
        ),
        _q(
            "What are the TC39 proposal stages?",
            "A proposal moves through numbered stages. Stage 0 is an idea, stage 1 is a formal proposal, stage 2 "
            "is a draft with a spec text, stage 3 is a candidate waiting for implementation feedback, and stage 4 "
            "means it is finished and will be in the next yearly edition. Stage 4 needs two shipping "
            "implementations and tests.",
        ),
    ),
)

_TYPESCRIPT = Topic(
    id="history-typescript",
    name="TypeScript's History",
    blurb="Microsoft, Anders Hejlsberg, why JavaScript needed types, and the compiler's move to Go.",
    order=730,
    group=_G,
    questions=(
        _q(
            "Who made TypeScript and when did it appear?",
            "Microsoft, led by Anders Hejlsberg. It was announced in October 2012, and version 1.0 followed in "
            "April 2014. It was developed in the open from the start, and the compiler is open source under the "
            "Apache license.",
        ),
        _q(
            "Who is Anders Hejlsberg?",
            "A Danish engineer who designed some of the most influential languages of the last decades. He wrote "
            "the Turbo Pascal compiler at Borland, was the chief architect of Delphi, and after moving to "
            "Microsoft in 1996 became the lead architect of C#. He then led TypeScript.",
        ),
        _q(
            "Why was TypeScript created?",
            "JavaScript codebases were getting huge, and without types, editors could not reliably offer "
            "completion, safe renaming or early error checking, so large teams struggled to maintain them. "
            "TypeScript added an optional static type system on top of JavaScript so that tools could understand "
            "the code, without asking anyone to leave the language they already used.",
            "Why a superset instead of a brand new language?",
        ),
        _q(
            "What does structural typing mean in TypeScript?",
            "Types are compatible when their shape matches, not when they share a declared name or inheritance. "
            "If an object has the fields and methods a type asks for, it fits, even if nobody said it implements "
            "that type. This was a deliberate choice, because it matches how JavaScript code already passes "
            "plain objects around, and it differs from the nominal typing of C# and Java.",
        ),
        _q(
            "What does it mean that TypeScript is a superset of JavaScript?",
            "Every valid JavaScript program is also a valid TypeScript program, so you can adopt it one file at "
            "a time. The type annotations are checked by the compiler and then erased, so the output is plain "
            "JavaScript that runs anywhere, and the types cost nothing at runtime.",
        ),
        _q(
            "What did TypeScript 2.0 add for null safety?",
            "TypeScript 2.0, released in 2016, introduced strict null checking. With the strictNullChecks option "
            "on, null and undefined are no longer members of every type, so a value of type string cannot be "
            "null, and you must handle the missing case. The umbrella strict flag, which turns on a group of "
            "such checks, came in 2.3.",
            "What does the compiler make you do with a possibly undefined value?",
        ),
        _q(
            "Which TypeScript versions brought which type features?",
            "Union types and type guards came in 1.4, in 2015. Conditional types arrived in 2.8, in 2018, and "
            "template literal types in 4.1, in 2020. The satisfies operator came in 4.9, in 2022. Each step made "
            "it possible to describe more of what real JavaScript libraries do.",
        ),
        _q(
            "How did Angular and open source help TypeScript?",
            "In 2015 the Angular team at Google chose TypeScript for Angular 2, which gave it a huge audience and "
            "credibility beyond Microsoft. After that, editors, frameworks and libraries steadily moved to it, "
            "and it became the default for a large share of professional JavaScript work.",
        ),
        _q(
            "What is DefinitelyTyped?",
            "A community-maintained repository of type declaration files, with the .d.ts extension, that describe "
            "the shapes of libraries written in plain JavaScript. They are published under the @types name on "
            "npm, so you can install types for a library whose authors did not write TypeScript.",
        ),
        _q(
            "Can Node run TypeScript directly?",
            "Node added built-in type stripping, first behind a flag in version 22 and on by default from 23.6. "
            "It simply erases the type annotations and runs the rest, so it only works with syntax that is plain "
            "JavaScript once the types are removed, and it does no type checking itself.",
        ),
        _q(
            "What did the TypeScript team announce about its compiler in 2025?",
            "In March 2025 the team announced it was porting the compiler and language service to native code "
            "written in Go, for around ten times faster builds and lower memory use. The native version is "
            "planned to become TypeScript 7, after the existing JavaScript-based line of versions.",
            "What does ten times faster change for a big project?",
        ),
        _q(
            "Why did the team pick Go for the port?",
            "Hejlsberg explained that Go's structure was close to the existing compiler code, so the port could "
            "keep the same shape instead of being a rewrite. Go has a garbage collector, which the compiler's "
            "graph of linked data structures relies on, and it makes parallel work easy. The team said Rust "
            "would have forced a big redesign.",
        ),
    ),
)

_C = Topic(
    id="history-c",
    name="C's History",
    blurb="Dennis Ritchie at Bell Labs, B and BCPL, Unix, K&R, and what each standard added.",
    order=740,
    group=_G,
    questions=(
        _q(
            "Who created C, and where and when?",
            "Dennis Ritchie at Bell Labs, in the early 1970s, with 1972 as the usual date for its first working "
            "form. He developed it on a DEC PDP-11 as a systems language that was a step above assembly, so that "
            "the Unix operating system could be written in something more portable.",
            "Why was assembly a problem for Unix?",
        ),
        _q(
            "Where did the name C come from, and what are B and BCPL?",
            "BCPL was a simple language by Martin Richards from the 1960s. Ken Thompson made a stripped-down "
            "version called B for early Unix, around 1969 and 1970. B had no types, which was a poor fit for the "
            "PDP-11, so Ritchie added types and more, and called the result C, the next letter in the alphabet.",
        ),
        _q(
            "Why is C tied to Unix?",
            "Unix was first written in assembly, and in around 1973 its kernel was rewritten in C. That was a "
            "bold move at the time, and it proved that an operating system could be written in a high-level "
            "language and moved to different hardware by recompiling. C spread together with Unix.",
        ),
        _q(
            "What does K&R stand for in C?",
            "The book The C Programming Language by Brian Kernighan and Dennis Ritchie, first published in 1978. "
            "For years it was the only description of C, so people called the language of that era K&R C. It "
            "popularised the hello, world program as the first thing you write in a new language.",
        ),
        _q(
            "What was different about K&R C before the standard?",
            "It had no function prototypes. Function definitions used the old style, listing parameter names "
            "first and declaring their types on the lines after, and a call was not checked against the "
            "declaration. The ANSI standard added prototypes, borrowed from C++, to catch such mistakes.",
        ),
        _q(
            "What are C89 and C90?",
            "The first standard. ANSI approved it in 1989, as C89, and ISO adopted the same text in 1990, as C90, "
            "so they are the same language. It added function prototypes, void, const and volatile, and a "
            "standard library, which ended the era of every compiler doing its own thing.",
            "What is the difference between C89 and C90?",
        ),
        _q(
            "What did C99 add?",
            "Single-line // comments, inline functions, the long long type, stdint.h with fixed-width integers, "
            "bool through stdbool.h, variable-length arrays, declarations in the middle of a block, designated "
            "initializers, compound literals and the restrict keyword.",
            "Which of those did C11 later make optional?",
        ),
        _q(
            "What did C11 add?",
            "A memory model with the _Atomic type and an optional threads library, the _Generic selection "
            "expression, _Static_assert for compile-time checks, anonymous structs and unions, and alignment "
            "control. It also made variable-length arrays an optional feature instead of a requirement.",
        ),
        _q(
            "What is special about C17?",
            "It was a bug-fix release. C17, published in 2018 and also called C18, added no new features. It only "
            "corrected defects and ambiguities found in the C11 text, so a program that compiles as C11 means "
            "the same in C17.",
        ),
        _q(
            "Which new keywords did C23 introduce?",
            "bool, true and false became real keywords, so you no longer include stdbool.h. nullptr, borrowed from "
            "C++, is a proper null pointer constant with its own type. C23 also added constexpr for objects and "
            "auto for type inference.",
        ),
        _q(
            "What else does C23 add besides the new keywords?",
            "The typeof operator, which gives the type of an expression, the #embed directive, which includes a "
            "binary file's bytes at compile time, and digit separators, so you can write 1'000'000. It also added "
            "binary literals such as 0b1010.",
        ),
        _q(
            "What prize did Ritchie and Thompson share?",
            "The Turing Award in 1983, for their work on generic operating systems theory and for the "
            "implementation of the Unix operating system. Ritchie died in October 2011, and his language is still "
            "the base layer under most operating systems and many other languages.",
        ),
    ),
)

_CPP = Topic(
    id="history-cpp",
    name="C++'s History",
    blurb="C with Classes, the ++ joke, the STL, and what each standard from C++98 to C++23 added.",
    order=750,
    group=_G,
    questions=(
        _q(
            "Who created C++ and why?",
            "Bjarne Stroustrup at Bell Labs, starting in 1979. He had used Simula for his PhD and loved its "
            "classes, but found it too slow for real systems work, so he added classes to C. The first name was "
            "C with Classes, and the goal was to keep C's speed while allowing high-level abstraction.",
        ),
        _q(
            "Why is it called C++?",
            "The language was renamed from C with Classes to C++ in 1983, a name credited to Rick Mascitti. The "
            "++ is C's increment operator, so the name is a joke meaning one step beyond C. Pre-increment would "
            "have been a more careful reading, which Stroustrup noted, but it sounded like a successor.",
        ),
        _q(
            "How did the first C++ compiler work?",
            "Stroustrup's tool, Cfront, translated C++ into C, and an ordinary C compiler finished the job. The "
            "language was released outside Bell Labs in 1985 together with his book The C++ Programming "
            "Language, which acted as the reference until a standard existed.",
        ),
        _q(
            "What did the first C++ standard, C++98, include?",
            "The first ISO standard, published in 1998, included templates, exceptions, namespaces, the cast "
            "operators and the standard library with the STL. A small corrective release, C++03, followed in "
            "2003. Then a long wait began for the next major version.",
        ),
        _q(
            "Where did the STL come from?",
            "Alexander Stepanov designed it, working at HP and Silicon Graphics, as a library of containers, "
            "iterators and algorithms built with generic programming. The committee voted it into the C++ "
            "standard in 1994, and it shipped as part of C++98.",
        ),
        _q(
            "Why is C++11 called a new language?",
            "It was the biggest change since the first standard, after a long wait during which it was jokingly "
            "named C++0x. It added auto type deduction, range-based for loops, lambda expressions, nullptr, "
            "constexpr, the standard threading library and move semantics, which changed how good code is "
            "written.",
            "How do move semantics avoid copying?",
        ),
        _q(
            "Which smart pointers came with C++11?",
            "std::unique_ptr, for sole ownership, and std::shared_ptr, for shared ownership with reference "
            "counting, along with weak_ptr. They replaced the flawed std::auto_ptr, which was deprecated in "
            "C++11 and removed in C++17, and they made owning raw new and delete in application code old "
            "fashioned.",
        ),
        _q(
            "What was the C++14 release about?",
            "A smaller refinement of C++11. It added generic lambdas that take auto parameters, deduced return "
            "types for normal functions, std::make_unique, binary literals and digit separators. Its main "
            "purpose was to polish rough edges.",
        ),
        _q(
            "What did C++17 add?",
            "Vocabulary types such as std::optional, std::variant and std::string_view, structured bindings, if "
            "constexpr, fold expressions, inline variables, std::filesystem and parallel algorithms. It was "
            "mostly about making everyday code shorter and safer.",
        ),
        _q(
            "What were the four big features of C++20?",
            "Concepts, which name and check requirements on template arguments, ranges, a composable way to work "
            "with sequences, coroutines, and modules, which are meant to replace the header include model. It "
            "also added the three-way comparison operator <=> and std::format.",
        ),
        _q(
            "What did C++23 add?",
            "std::print, a simple formatted output function, std::expected for returning a value or an error "
            "without exceptions, deducing this for member functions, std::mdspan for multidimensional views, and "
            "the ability to write import std to get the whole standard library.",
        ),
        _q(
            "How often does C++ get a new standard?",
            "Every three years, on a release train agreed after the long wait for C++11. That gave C++11, 14, "
            "17, 20 and 23. The ISO committee, known as WG21, aims to ship what is ready on schedule instead of "
            "delaying everything for one big feature, and compilers often support features before the final "
            "document.",
            "Why did the committee stop waiting for big features?",
        ),
    ),
)

_SQL = Topic(
    id="history-sql",
    name="SQL's History",
    blurb="Codd's relational model, SEQUEL at IBM, the standards, and the lineage of SQLite, PostgreSQL and MySQL.",
    order=760,
    group=_G,
    questions=(
        _q(
            "Where did the relational model come from?",
            "From Edgar F. Codd, an IBM researcher, who published A Relational Model of Data for Large Shared "
            "Data Banks in 1970. He proposed storing data in tables of rows and columns and querying it by what "
            "you want instead of how to find it, using mathematical set theory. SQL is the language that grew "
            "out of that idea.",
            "What did people use before relational databases?",
        ),
        _q(
            "Who created SEQUEL, and what did the name mean?",
            "Donald Chamberlin and Raymond Boyce at IBM, around 1973 and 1974, for the System R research "
            "project. SEQUEL stood for Structured English Query Language, because they wanted queries a "
            "non-programmer could read.",
        ),
        _q(
            "Why did SEQUEL become SQL?",
            "The name SEQUEL clashed with an existing trademark, so the vowels were dropped and it became SQL, "
            "for Structured Query Language. The pronunciation sequel stuck among many people anyway.",
        ),
        _q(
            "Who shipped the first commercial SQL database?",
            "Oracle, which was then called Relational Software, Inc., released the first commercial SQL database "
            "in 1979, ahead of IBM itself. IBM's own SQL/DS followed in 1981 and DB2 in 1983. It is a famous "
            "example of a company beating the inventor to the market.",
        ),
        _q(
            "When did SQL become a standard?",
            "ANSI published the first SQL standard in 1986, and ISO adopted it in 1987. That first version was "
            "small, and every vendor kept extras of its own, which is why the dialects still differ today.",
        ),
        _q(
            "What did SQL-92 bring?",
            "A big expansion, also called SQL2. It standardised the explicit JOIN syntax with ON, including "
            "outer joins, and added CASE expressions, CAST, subqueries in more places and the date and time "
            "types. A great deal of the SQL taught today is SQL-92.",
        ),
        _q(
            "What did SQL:1999 add?",
            "Recursive queries through WITH RECURSIVE, the common table expressions that handle hierarchies such "
            "as org charts. It also added triggers, a boolean type, user-defined types and the beginnings of "
            "procedural features.",
        ),
        _q(
            "What did SQL:2003 add?",
            "Window functions, with OVER, PARTITION BY and functions such as ROW_NUMBER and RANK, which let you "
            "compute over related rows without collapsing them. It also added MERGE, identity columns and "
            "sequence generators, and XML support.",
        ),
        _q(
            "Is it pronounced S-Q-L or sequel?",
            "Both are used and both are correct. The standard says S-Q-L, the letters, since the name was "
            "changed from SEQUEL, but the old pronunciation stuck for many people. Microsoft's product is read as "
            "sequel server, while MySQL is officially My S-Q-L.",
            "Which pronunciation should you use in an interview?",
        ),
        _q(
            "Who made SQLite, and why is it everywhere?",
            "D. Richard Hipp, who released it in 2000. It is a library that keeps a whole database in a single "
            "file with no server to run, and it is public domain. It is built into phones, browsers and "
            "countless apps, and it is often described as the most widely deployed database engine in the world.",
        ),
        _q(
            "Where does PostgreSQL come from?",
            "From the Ingres project at UC Berkeley, led by Michael Stonebraker in the 1970s. He started a "
            "successor in 1986 called Postgres, meaning after Ingres. SQL support was added in 1995, and in 1996 "
            "the project was renamed PostgreSQL.",
        ),
        _q(
            "What is the story of MySQL and its dolphin?",
            "Michael Widenius, David Axmark and Allan Larsson founded the Swedish company MySQL AB, and the "
            "first version came out in 1995. The My comes from Widenius's daughter, My. The dolphin logo is named "
            "Sakila. Sun bought the company in 2008 and Oracle took over Sun in 2010, so Widenius started the "
            "MariaDB fork.",
        ),
    ),
)

_DART = Topic(
    id="history-dart-flutter",
    name="Dart & Flutter's History",
    blurb="Google's JavaScript replacement that became Flutter's language, and the versions that mattered.",
    order=770,
    group=_G,
    questions=(
        _q(
            "When and why did Google announce Dart?",
            "In October 2011 at the GOTO conference in Aarhus. Google pitched Dart as a structured, more "
            "scalable language for building web apps, one that could eventually replace JavaScript, whose design "
            "its engineers felt could not be fixed.",
        ),
        _q(
            "Who were the founders of Dart?",
            "Lars Bak and Kasper Lund. Bak had worked on virtual machines for decades, including Self, "
            "Strongtalk, Sun's HotSpot JVM and the V8 engine in Chrome, and Lund was also on the V8 team. They "
            "set out to build a language whose design made fast virtual machines easy.",
        ),
        _q(
            "Why did the plan to replace JavaScript fail?",
            "The plan was to build a Dart virtual machine into Chrome and ship a special build called Dartium. "
            "The other browser makers would not follow, and in 2015 Google dropped the idea of Dart in Chrome. "
            "Dart was left compiling to JavaScript, and it looked for another purpose.",
        ),
        _q(
            "What changed from Dart 1 to Dart 2?",
            "Dart 1.0 came out in November 2013 with optional types. Dart 2, in 2018, made the language "
            "statically typed with a sound type system, so a variable's declared type can be trusted. It also "
            "made the new keyword optional, and it was a rebuild of the language for Flutter.",
        ),
        _q(
            "When did Flutter appear?",
            "Flutter started as an experiment called Sky, shown in 2015. Google announced the framework in "
            "beta in 2017, and Flutter 1.0 was released in December 2018 at the Flutter Live event. It lets one "
            "codebase draw its own interface on phones, and later the web and desktop.",
            "What does it mean that Flutter draws its own widgets?",
        ),
        _q(
            "Why did Flutter choose Dart?",
            "Dart can be compiled ahead of time to fast native code for release builds, and it can run on a "
            "virtual machine with just-in-time compilation in development, which makes hot reload possible. Its "
            "quick allocation of many short-lived objects suits a UI framework.",
        ),
        _q(
            "What is hot reload and when did it appear?",
            "Hot reload injects changed code into the running app and rebuilds the widgets without restarting, "
            "so your state is kept and the new code appears in a second or so. It has been part of Flutter since "
            "its early public releases, and it depends on Dart's just-in-time virtual machine.",
        ),
        _q(
            "When did Dart get sound null safety?",
            "Dart 2.12, in March 2021, along with Flutter 2. After it, a type such as String cannot hold null "
            "unless you write String?, and the compiler proves the rest. A migration period let old and new code "
            "mix.",
            "What does sound mean in that phrase?",
        ),
        _q(
            "What did Dart 3 change?",
            "Dart 3, released in May 2023, added records, pattern matching and class modifiers such as sealed, "
            "base, final and interface, and it also made null safety mandatory, dropping the old unsound mode.",
        ),
        _q(
            "Which Dart version introduced which feature?",
            "Dart 2.7, in 2019, added extension methods. Dart 2.12 brought sound null safety. Dart 2.17, in "
            "2022, added enhanced enums and super parameters. Dart 3.0 added records, patterns and sealed "
            "classes.",
        ),
        _q(
            "Which platforms does Flutter run on, and since when?",
            "It began with Android and iOS. Flutter 2, in 2021, made web support stable, and Flutter 3, in May "
            "2022, added stable Windows, macOS and Linux desktop. Embedded devices are also targeted.",
        ),
        _q(
            "What is Impeller?",
            "Flutter's newer rendering engine, built to replace Skia, with shaders compiled ahead of time to "
            "avoid the jank of compiling them while the app runs. It became the default on iOS around 2023.",
        ),
    ),
)

_RUST = Topic(
    id="history-rust",
    name="Rust's History",
    blurb="From a side project to Mozilla, Servo, 1.0, editions, the foundation, and the Linux kernel.",
    order=780,
    group=_G,
    questions=(
        _q(
            "How did Rust start?",
            "As a personal side project of Graydon Hoare, a Mozilla employee, starting in 2006. The story he "
            "tells is that the elevator in his apartment building was broken by a software crash, and he thought "
            "we ought to be able to write software that does not crash, which pushed him to design a safer "
            "systems language.",
            "What problem was he trying to solve in systems languages?",
        ),
        _q(
            "When did Mozilla get involved?",
            "Mozilla started sponsoring the project officially in 2009, and it was announced publicly in 2010. "
            "The first compiler was written in OCaml, and in 2011 the compiler became self-hosted, meaning "
            "rustc compiled itself.",
        ),
        _q(
            "What was the Servo project at Mozilla?",
            "An experimental browser engine written in Rust by Mozilla Research, started in the early 2010s, "
            "which was designed for parallelism. It was Rust's first big proving ground. Parts of it, notably "
            "the Stylo CSS engine, were merged into Firefox 57 in 2017.",
        ),
        _q(
            "When was Rust 1.0, and what did it promise?",
            "Rust 1.0 was released on May 15, 2015. It promised stability: code that compiles on 1.0 should "
            "keep compiling on later releases. New versions have since come out on a six-week schedule.",
        ),
        _q(
            "What are Rust editions?",
            "Opt-in milestones that allow small breaking changes without splitting the ecosystem. The editions "
            "so far are 2015, 2018, 2021 and 2024. Each crate picks an edition, and crates from different "
            "editions can be linked together.",
            "Why can old and new editions be mixed?",
        ),
        _q(
            "When was the Rust Foundation created?",
            "In February 2021, as an independent non-profit to hold the trademarks and support the community. "
            "The founding members were AWS, Google, Huawei, Microsoft and Mozilla. It followed Mozilla's 2020 "
            "layoffs, which hit the Rust team.",
        ),
        _q(
            "Where does the name Rust come from?",
            "It is named after the rust fungi, a hardy group of plant pathogens. Hoare has said he liked "
            "them as organisms that are robust and distributed, and the name also fits a language that is close "
            "to the metal.",
        ),
        _q(
            "Who is Ferris in the Rust world?",
            "Ferris is the unofficial orange crab mascot of Rust. The name is a pun on ferrous, meaning "
            "containing iron, as in rust. Rust programmers call themselves Rustaceans, after crustaceans.",
        ),
        _q(
            "How has Rust done in developer surveys?",
            "In the Stack Overflow developer survey it was voted the most loved language every year from 2016 "
            "onwards for many years running, and later the most admired, after the wording changed. People who "
            "use it tend to want to keep using it.",
        ),
        _q(
            "When did Rust enter the Linux kernel?",
            "Rust support was merged into Linux 6.1, released in December 2022, as a second language beside C for "
            "writing drivers and other kernel code. Linus Torvalds accepted it after years of discussion.",
        ),
        _q(
            "Which Rust versions introduced which features?",
            "The question mark operator for error handling arrived in Rust 1.13, in 2016. async and await were "
            "stabilised in 1.39, in November 2019. The first const generics came in 1.51, in 2021, and let-else "
            "in 1.65, in 2022.",
        ),
        _q(
            "What did early Rust look like before 1.0?",
            "Very different. It had garbage-collected pointers and green threads at one point, and a runtime "
            "system. Before 1.0 the team removed those to keep Rust fast and runtime-free, and that left "
            "ownership and borrowing as the way it manages memory.",
        ),
    ),
)

_JAVA = Topic(
    id="history-java",
    name="Java's History",
    blurb="Oak and the Green project, write once run anywhere, Sun to Oracle, and the six-month releases.",
    order=790,
    group=_G,
    questions=(
        _q(
            "Who created Java and why?",
            "James Gosling, at Sun Microsystems, with the small Green team that started in 1991 and included "
            "Mike Sheridan and Patrick Naughton. They were building software for interactive TV set-top boxes "
            "and consumer devices, and wanted a safe, portable language that C++ was not.",
        ),
        _q(
            "Where did the names Oak and Java come from?",
            "Gosling called the language Oak, after the oak tree outside his office. It had to be renamed for "
            "trademark reasons, and the team chose Java, a slang word for coffee, in a brainstorming session "
            "around 1995. That is why the logo is a steaming cup.",
        ),
        _q(
            "When was Java released?",
            "It was announced publicly in May 1995 at the SunWorld conference, with Netscape announcing support "
            "for it in the browser. Java 1.0 was released in January 1996.",
        ),
        _q(
            "What does write once, run anywhere mean?",
            "It was Sun's slogan. The compiler turns Java source into bytecode, and each platform has a Java "
            "Virtual Machine that runs that bytecode, so the same compiled program runs on any system with a "
            "JVM. Critics joked that it was write once, debug everywhere.",
            "What does the JVM do that a plain compiler does not?",
        ),
        _q(
            "Why does the JVM matter beyond Java?",
            "It became a platform that many languages target. Scala, Kotlin, Groovy and Clojure all compile to "
            "JVM bytecode and use its libraries. Its just-in-time compiler and garbage collector have been "
            "improved for decades.",
        ),
        _q(
            "What happened to Java applets?",
            "Applets were small Java programs that ran inside a web page, the feature that made Java famous in "
            "the 1990s. They declined as browsers dropped plugin support, and the Applet API was deprecated in "
            "Java 9 and marked for removal in Java 17.",
        ),
        _q(
            "What did Java 5 add?",
            "The big update of 2004, released as 5.0 after 1.4. It added generics, annotations, enums, the "
            "enhanced for loop, autoboxing and varargs. Generics, in particular, were implemented with type "
            "erasure, which is why they are limited at runtime.",
            "What does type erasure mean for a List of strings?",
        ),
        _q(
            "What did Java 8 add?",
            "Released in March 2014, it added lambda expressions, the Stream API, default methods on "
            "interfaces, the Optional class and the new java.time date library. It moved Java toward a "
            "functional style, and it stayed in wide use for a very long time.",
        ),
        _q(
            "How did Oracle end up owning Java?",
            "Oracle announced it would buy Sun Microsystems in April 2009, and the deal closed in January 2010. "
            "Sun had already open-sourced Java under the GPL as OpenJDK in 2006 and 2007, so the reference "
            "implementation of Java today is the open source OpenJDK.",
        ),
        _q(
            "How often does Java release now, and what is an LTS?",
            "Since Java 9 in 2017, a new feature release comes out every six months, in March and September. "
            "Some are long-term support releases, which get updates for years: Java 8, 11, 17, 21 and 25 are "
            "the LTS versions.",
        ),
        _q(
            "When did Java get records?",
            "Records were previewed in Java 14 and 15, and became final in Java 16, in 2021. A record is a "
            "short way to declare an immutable data class, since the compiler generates the constructor, the "
            "accessors, equals, hashCode and toString.",
        ),
        _q(
            "Which later Java versions added var, text blocks, sealed classes and virtual threads?",
            "var for local type inference arrived in Java 10. Text blocks, with triple quotes, were finalised in "
            "Java 15. Sealed classes were final in Java 17, and virtual threads, which are lightweight threads, "
            "became final in Java 21.",
        ),
    ),
)

TOPICS = (_PYTHON, _JAVASCRIPT, _TYPESCRIPT, _C, _CPP, _SQL, _DART, _RUST, _JAVA)
