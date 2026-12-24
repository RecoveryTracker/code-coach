"""The Bash book, pages 1-13: from printing a word to deciding with `if`. Pages 14-25 are in content_bash2.py.

Every `expect` is worked out here in Python, from the practice folder's files (`F`), never copied from what Bash
printed: the tests run each reference script in the box and hold it to this. A row is (prompt, script, expected), and
the expected value may be a list of lines, a number or a string.
"""

from __future__ import annotations

from collections import Counter

from code_coach.bashbox import files
from code_coach.workbook import Exercise, Page

F = files()


def lines(name: str) -> list[str]:
    return F[name].splitlines()


def in_folder(folder: str) -> list[str]:
    """The names `ls` shows in a folder: sorted, without the hidden ones."""
    return sorted(p.split("/")[1] for p in F if p.startswith(folder + "/") and not p.split("/")[1].startswith("."))


ANIMALS, NOTES, LOG = lines("animals.txt"), lines("notes.txt"), lines("server.log")
NUMBERS = [int(x) for x in lines("numbers.txt")]
#: scores.csv without its header: (name, team, points)
SCORES = [(n, t, int(p)) for n, t, p in (x.split(",") for x in lines("scores.csv")[1:])]
#: server.log: (time, method, path, status, milliseconds)
HITS = [(a, b, c, d, int(e)) for a, b, c, d, e in (x.split() for x in LOG)]
TOP = sorted({p.split("/")[0] for p in F})


def show(value) -> str:
    return "\n".join(str(v) for v in value) if isinstance(value, (list, tuple)) else str(value)


def make_page(number: int, tier: str, slug: str, name: str, teaches: str, example: str, rows: list[tuple]) -> Page:
    page_id = f"sh-{slug}"
    return Page(
        id=page_id, number=number, name=name, teaches=teaches, example=example, languages=("bash",), tier=tier,
        exercises=tuple(
            Exercise(id=f"{page_id}-{i:02d}", prompt=prompt, shape=f"sh_{slug}",
                     args={"code": code, "expect": show(expect)})
            for i, (prompt, code, expect) in enumerate(rows, 1)),
    )


# ── Beginner ─────────────────────────────────────────────────

ECHO = make_page(
    1, "beginner", "echo", "Printing text",
    "`echo` prints whatever follows it. Quotes keep the text in one piece: without them Bash splits it at the spaces and "
    "prints the words with one space between them, however many you typed.",
    'echo "Hello,   world"   →   Hello,   world. Without the quotes the three spaces would come out as one.',
    [(f"Print the text {t}.", f'echo "{t}"', t) for t in
     ("Hello", "Good morning", "I am learning Bash", "One, two, three", "It works", "This is line one")]
    + [(f"Print the words {a} and {b} with exactly {n} spaces between them.", f'echo "{a}{" " * n}{b}"', a + " " * n + b)
       for a, b, n in (("left", "right", 5), ("near", "far", 3), ("in", "out", 8))]
    + [(f"Print {a} and {b} on two separate lines.", f'echo "{a}"\necho "{b}"', [a, b])
       for a, b in (("first", "second"), ("red", "blue"), ("start", "finish"), ("yes", "no"))]
    + [
        ("Print it's fine, with the apostrophe.", 'echo "it\'s fine"', "it's fine"),
        ("Print don't panic, with the apostrophe.", 'echo "don\'t panic"', "don't panic"),
        ('Print She said "hi", with the double quotes showing.', "echo 'She said \"hi\"'", 'She said "hi"'),
        ("Print the text $HOME exactly as written, dollar sign and all.", "echo '$HOME'", "$HOME"),
        ("Print a price of $5, dollar sign and all.", "echo 'a price of $5'", "a price of $5"),
        ("Print a star by itself: *.", 'echo "*"', "*"),
        ("Print three lines: a, then an empty line, then b.", 'echo "a"\necho\necho "b"', ["a", "", "b"]),
    ])

VAR = make_page(
    2, "beginner", "var", "Variables",
    "A variable keeps a value under a name. There are no spaces around the = when you set it, and a $ in front of the "
    "name when you use it. Put it in double quotes; single quotes would print the $ and the name themselves.",
    'pet="cat"\necho "My pet is a $pet"   →   My pet is a cat. Writing pet = "cat" would try to run a program called pet.',
    [(f"Set {n} to {v}, then print it.", f'{n}="{v}"\necho "${n}"', v)
     for n, v in (("name", "Ana"), ("city", "Denver"), ("color", "dark green"), ("count", "12"), ("file", "notes.txt"))]
    + [(f"Set {n} to {v}, then use the variable to print: {b}{v}{a}.", f'{n}="{v}"\necho "{b}${{{n}}}{a}"', f"{b}{v}{a}")
       for n, v, b, a in (("name", "Ben", "Hello, ", "!"), ("animal", "cat", "I have two ", "s"),
                          ("file", "report", "Saved as ", "_final.txt"), ("hours", "3", "It took ", "h"),
                          ("user", "eli", "/home/", "/music"))]
    + [(f"Set first to {a} and last to {b}, then use both to print: {b}, {a}.",
        f'first="{a}"\nlast="{b}"\necho "$last, $first"', f"{b}, {a}")
       for a, b in (("Ada", "Lovelace"), ("Alan", "Turing"), ("Grace", "Hopper"), ("Linus", "Torvalds"))]
    + [
        ("Set x to old, then set it to new, then print it.", 'x="old"\nx="new"\necho "$x"', "new"),
        ("Set a to one, copy a into b, set a to two, then print b.", 'a="one"\nb="$a"\na="two"\necho "$b"', "one"),
        ("Set word to go, then print it three times on one line with a space between.",
         'word="go"\necho "$word $word $word"', "go go go"),
        ("Set msg to a   b (three spaces inside), then print it with the spaces kept.", 'msg="a   b"\necho "$msg"', "a   b"),
        ("Set s to abc, add def to the end of it with +=, then print it.", 's="abc"\ns+="def"\necho "$s"', "abcdef"),
        ("Set price to 5, then print: price costs 5, using the variable for the number.",
         'price=5\necho "price costs $price"', "price costs 5"),
    ])


def _sum(text: str) -> int:
    """The arithmetic, by Python: Bash cuts a division toward zero."""
    return int(eval(text.replace("/", "//"), {"__builtins__": {}}))  # noqa: S307 - the expressions are in this file


MATH = make_page(
    3, "beginner", "math", "Arithmetic",
    "Bash treats everything as text until you put it inside $(( )). In there it is whole-number arithmetic: + - * / and "
    "% for the remainder. Division drops whatever is after the point.",
    'echo $(( 17 / 5 ))   →   3, not 3.4, and $(( 17 % 5 )) is the 2 left over. Plain echo 17 / 5 would just print the text.',
    [(f"Work out {t} and print the answer.", f"echo $(( {t} ))", _sum(t))
     for t in ("7 + 8", "50 - 18", "6 * 9", "100 / 7", "100 % 7", "2 + 3 * 4", "(2 + 3) * 4", "9 * 9 - 1")]
    + [(f"Set n to {n}, then print n times {k}.", f"n={n}\necho $(( n * {k} ))", n * k) for n, k in ((12, 4), (25, 8), (7, 11))]
    + [(f"Set n to {n}, add {k} to it, then print it.", f"n={n}\nn=$(( n + {k} ))\necho \"$n\"", n + k)
       for n, k in ((10, 5), (99, 1), (40, 27))]
    + [(f"Set a to {a} and b to {b}, then print a line reading {a} + {b} = {a + b}, with the total worked out.",
        f'a={a}\nb={b}\necho "$a + $b = $(( a + b ))"', f"{a} + {b} = {a + b}") for a, b in ((3, 4), (15, 27), (60, 45))]
    + [
        ("Set minutes to 135, then print it as hours and minutes, like 2h 15m, working both out.",
         'minutes=135\necho "$(( minutes / 60 ))h $(( minutes % 60 ))m"', f"{135 // 60}h {135 % 60}m"),
        ("Print 2 to the power of 10.", "echo $(( 2 ** 10 ))", 2 ** 10),
        ("Set i to 5, increase it by one with ++, then print it.", 'i=5\n(( i++ ))\necho "$i"', 6),
    ])

LS = make_page(
    4, "beginner", "ls", "Looking around",
    "`ls` lists files. A * in a name stands for any text and a ? for any one character, and Bash swaps the pattern for the "
    "names that match before the command runs. Names starting with a dot stay hidden unless you ask with -A.",
    "ls photos/*.jpg   →   photos/beach.jpg, photos/dog.jpg and photos/sunset.jpg, one per line. The hidden one is left out.",
    [
        ("List what is in the practice folder.", "ls", [n for n in TOP]),
        ("List what is in the recipes folder.", "ls recipes", in_folder("recipes")),
        ("List what is in the photos folder.", "ls photos", in_folder("photos")),
        ("List what is in the photos folder, including the hidden file.", "ls -A photos",
         sorted([*in_folder("photos"), ".private.jpg"])),
        ("List every .txt file in the practice folder.", "ls *.txt", [n for n in TOP if n.endswith(".txt")]),
        ("List every .jpg file in photos, with the folder in front of each name.", "ls photos/*.jpg",
         ["photos/" + n for n in in_folder("photos") if n.endswith(".jpg")]),
        ("List every .png file in photos, with the folder in front of each name.", "ls photos/*.png",
         ["photos/" + n for n in in_folder("photos") if n.endswith(".png")]),
        ("List every .txt file whose name starts with n.", "ls n*.txt", [n for n in TOP if n[0] == "n"]),
        ("List every file whose name starts with s.", "ls s*", [n for n in TOP if n[0] == "s"]),
        ("List the photos whose name is three characters and then .jpg, with the folder in front.", "ls photos/???.jpg",
         ["photos/dog.jpg"]),
        ("List the photos called cat or dog, with any ending, with the folder in front.", "ls photos/{cat,dog}.*",
         ["photos/cat.png", "photos/dog.jpg"]),
        ("List the recipes folder in reverse order.", "ls -r recipes", in_folder("recipes")[::-1]),
        ("List the file called apple pie.txt in recipes, with the folder in front. Mind the space.",
         'ls "recipes/apple pie.txt"', "recipes/apple pie.txt"),
        ("Print the full path of the folder you are in.", "pwd", "/home/learner/practice"),
        ("Go into recipes, then print the full path of the folder you are in.", "cd recipes\npwd",
         "/home/learner/practice/recipes"),
        ("Go into photos, come back up one folder with .., then print where you are.", "cd photos\ncd ..\npwd",
         "/home/learner/practice"),
        ("Go up one folder from where you start, then list what is there.", "cd ..\nls", "practice"),
        ("Go into photos, then list the .jpg files there.", "cd photos\nls *.jpg",
         [n for n in in_folder("photos") if n.endswith(".jpg")]),
        ("Go into photos, then list the recipes folder from there.", "cd photos\nls ../recipes", in_folder("recipes")),
        ("Print the names of all .csv and .log files on one line, using a pattern and no list command.", "echo *.csv *.log",
         "scores.csv server.log"),
    ])

HEAD = make_page(
    5, "beginner", "head", "The start and end of a file",
    "`cat` prints a whole file, `head -n 3` its first three lines and `tail -n 3` its last three. `tail -n +2` is the odd "
    "one out: it prints from line 2 onwards, which is how you skip a header.",
    "head -n 2 animals.txt   →   cat, then dog. The file is only read as far as it needs to be.",
    [
        ("Print all of recipes/bread.txt.", "cat recipes/bread.txt", lines("recipes/bread.txt")),
        ("Print all of recipes/soup.txt.", "cat recipes/soup.txt", lines("recipes/soup.txt")),
        ("Print recipes/bread.txt and then recipes/soup.txt, with one command.", "cat recipes/bread.txt recipes/soup.txt",
         lines("recipes/bread.txt") + lines("recipes/soup.txt")),
        ("Print all of apple pie.txt from recipes. Mind the space.", 'cat "recipes/apple pie.txt"',
         lines("recipes/apple pie.txt")),
    ]
    + [(f"Print the first {n} lines of {f}.", f"head -n {n} {f}", lines(f)[:n])
       for f, n in (("animals.txt", 3), ("scores.csv", 1), ("server.log", 5), ("notes.txt", 2))]
    + [(f"Print the last {n} lines of {f}.", f"tail -n {n} {f}", lines(f)[-n:])
       for f, n in (("animals.txt", 2), ("server.log", 3), ("notes.txt", 1), ("numbers.txt", 4))]
    + [(f"Print {f} from line {n} to the end.", f"tail -n +{n} {f}", lines(f)[n - 1:])
       for f, n in (("scores.csv", 2), ("animals.txt", 7), ("notes.txt", 4))]
    + [(f"Print only line {n} of {f}.", f"head -n {n} {f} | tail -n 1", lines(f)[n - 1])
       for f, n in (("animals.txt", 5), ("server.log", 7), ("notes.txt", 3))]
    + [
        ("Print animals.txt without its last 4 lines.", "head -n -4 animals.txt", ANIMALS[:-4]),
        ("Print recipes/bread.txt from the last line to the first.", "tac recipes/bread.txt",
         lines("recipes/bread.txt")[::-1]),
    ])

GREP = make_page(
    6, "beginner", "grep", "Finding lines",
    "`grep` prints the lines of a file that contain some text. -i ignores capitals, -v prints the lines that do not "
    "match, -c counts them, -n puts the line number in front, and -w wants a whole word.",
    'grep "TODO" notes.txt   →   the two lines with TODO in them. grep -i finds a third, because it accepts todo as well.',
    [(f"Print the lines of {f} that contain {t}.", f'grep "{t}" {f}', [x for x in lines(f) if t in x])
     for f, t in (("notes.txt", "TODO"), ("server.log", "/login"), ("scores.csv", "blue"), ("notes.txt", "the"),
                  ("server.log", "404"))]
    + [(f"Print the lines of {f} that contain {t}, in capitals or not.", f'grep -i "{t}" {f}',
        [x for x in lines(f) if t.lower() in x.lower()]) for f, t in (("notes.txt", "todo"), ("scores.csv", "e"), ("server.log", "post"))]
    + [(f"Print the lines of {f} that do not contain {t}.", f'grep -v "{t}" {f}', [x for x in lines(f) if t not in x])
       for f, t in (("animals.txt", "cat"), ("scores.csv", "red"), ("server.log", "GET"))]
    + [(f"Count the lines of {f} that contain {t}.", f'grep -c "{t}" {f}', sum(t in x for x in lines(f)))
       for f, t in (("animals.txt", "dog"), ("server.log", "200"), ("notes.txt", "a"))]
    + [(f"Print the lines of {f} that contain {t}, with their line numbers, like 3:text.", f'grep -n "{t}" {f}',
        [f"{i}:{x}" for i, x in enumerate(lines(f), 1) if t in x]) for f, t in (("notes.txt", "TODO"), ("animals.txt", "owl"))]
    + [
        ("Print the lines of notes.txt that start with TODO.", 'grep "^TODO" notes.txt', [x for x in NOTES if x.startswith("TODO")]),
        ("Print the lines of server.log that end with a space and then 9.", 'grep " 9$" server.log', [x for x in LOG if x.endswith(" 9")]),
        ("Print the lines of numbers.txt that are exactly 7, not 70 or 17.", 'grep -x "7" numbers.txt',
         [n for n in NUMBERS if n == 7]),
        ("Print the names of the files in recipes that contain the word water, with the folder in front.",
         'grep -l "water" recipes/*', [f for f in sorted(F) if f.startswith("recipes/") and "water" in F[f]]),
    ])

WC = make_page(
    7, "beginner", "wc", "Counting",
    "`wc -l` counts lines, -w words and -c characters. Given a file name it prints the name too; feed it the file with < "
    "instead and you get the number alone. A | does the same with another command's output.",
    "wc -l < animals.txt   →   10. With wc -l animals.txt it would be 10 animals.txt.",
    [(f"Print how many lines {f} has: only the number.", f"wc -l < {f}", len(lines(f)))
     for f in ("animals.txt", "notes.txt", "server.log", "recipes/soup.txt")]
    + [(f"Print how many words {f} has: only the number.", f"wc -w < {f}", len(F[f].split()))
       for f in ("notes.txt", "server.log", "animals.txt")]
    + [(f"Print how many characters {f} has: only the number.", f"wc -c < {f}", len(F[f]))
       for f in ("numbers.txt", "recipes/bread.txt", "animals.txt")]
    + [(f"Print how many lines {f} has, with the file name after the number.", f"wc -l {f}", f"{len(lines(f))} {f}")
       for f in ("scores.csv", "numbers.txt")]
    + [(f"Count the files in {d}, leaving out hidden ones.", f"ls {d} | wc -l", len(in_folder(d))) for d in ("photos", "recipes")]
    + [
        ("Count the things in the practice folder.", "ls | wc -l", len(TOP)),
        ("Count the .txt files in the practice folder.", "ls *.txt | wc -l", sum(n.endswith(".txt") for n in TOP)),
        ("Count the players in scores.csv. The first line is a header, not a player.", "tail -n +2 scores.csv | wc -l", len(SCORES)),
        ("Count the words on the last line of notes.txt.", "tail -n 1 notes.txt | wc -w", len(NOTES[-1].split())),
        ("Count the words in the first 3 lines of notes.txt.", "head -n 3 notes.txt | wc -w", len(" ".join(NOTES[:3]).split())),
        ("Count the lines of bread.txt and soup.txt in recipes together: only the number.",
         "cat recipes/bread.txt recipes/soup.txt | wc -l", len(lines("recipes/bread.txt")) + len(lines("recipes/soup.txt"))),
    ])

_COUNTS = Counter(ANIMALS)
_BLUE = [x for x in lines("scores.csv") if "blue" in x]

SORT = make_page(
    8, "beginner", "sort", "Sorting and repeats",
    "`sort` puts lines in order as text, so 100 comes before 7; -n sorts them as numbers and -r turns the order round. "
    "`uniq` drops a repeat only when it is next to its twin, which is why it nearly always follows sort.",
    "sort animals.txt | uniq   →   bee, cat, dog, fox, hen, owl. Without the sort, uniq would drop nothing at all.",
    [
        ("Print animals.txt in alphabetical order.", "sort animals.txt", sorted(ANIMALS)),
        ("Print recipes/soup.txt in alphabetical order.", "sort recipes/soup.txt", sorted(lines("recipes/soup.txt"))),
        ("Print notes.txt in order, capitals first.", "sort notes.txt", sorted(NOTES)),
        ("Print animals.txt in reverse alphabetical order.", "sort -r animals.txt", sorted(ANIMALS, reverse=True)),
        ("Print numbers.txt from smallest to largest.", "sort -n numbers.txt", sorted(NUMBERS)),
        ("Print numbers.txt from largest to smallest.", "sort -rn numbers.txt", sorted(NUMBERS, reverse=True)),
        ("Print numbers.txt sorted as text, not as numbers, so 100 comes first.", "sort numbers.txt", sorted(map(str, NUMBERS))),
        ("Print the smallest number in numbers.txt.", "sort -n numbers.txt | head -n 1", min(NUMBERS)),
        ("Print the largest number in numbers.txt.", "sort -n numbers.txt | tail -n 1", max(NUMBERS)),
        ("Print the three largest numbers in numbers.txt, largest first.", "sort -rn numbers.txt | head -n 3",
         sorted(NUMBERS, reverse=True)[:3]),
        ("Print each animal in animals.txt once, in alphabetical order.", "sort animals.txt | uniq", sorted(_COUNTS)),
        ("Print each number in numbers.txt once, smallest first.", "sort -n numbers.txt | uniq", sorted(set(NUMBERS))),
        ("Count how many different animals are in animals.txt.", "sort animals.txt | uniq | wc -l", len(_COUNTS)),
        ("Count how many different numbers are in numbers.txt.", "sort numbers.txt | uniq | wc -l", len(set(NUMBERS))),
        ("Print only the animals that appear more than once, each once, in alphabetical order.", "sort animals.txt | uniq -d",
         sorted(a for a, n in _COUNTS.items() if n > 1)),
        ("Print only the animals that appear exactly once, in alphabetical order.", "sort animals.txt | uniq -u",
         sorted(a for a, n in _COUNTS.items() if n == 1)),
        ("Print the ingredients of bread.txt and soup.txt in recipes as one alphabetical list with no repeats.",
         "sort -u recipes/bread.txt recipes/soup.txt", sorted({*lines("recipes/bread.txt"), *lines("recipes/soup.txt")})),
        ("Print the lines of scores.csv that contain blue, in reverse alphabetical order.", 'grep "blue" scores.csv | sort -r',
         sorted(_BLUE, reverse=True)),
        ("Print the animal that comes last in the alphabet.", "sort animals.txt | tail -n 1", max(ANIMALS)),
        ("Print the ingredients that bread.txt and soup.txt in recipes have in common, in alphabetical order.",
         "sort recipes/bread.txt recipes/soup.txt | uniq -d",
         sorted(set(lines("recipes/bread.txt")) & set(lines("recipes/soup.txt")))),
    ])

# ── Intermediate ─────────────────────────────────────────────

FILES = make_page(
    9, "intermediate", "files", "Making and moving files",
    "`mkdir` makes a folder, `touch` an empty file, `cp` copies, `mv` moves or renames, and `rm` deletes with no bin to "
    "get it back from. This folder starts fresh on every run, so here you can practise all of them safely.",
    "mkdir backup\ncp notes.txt backup\nls backup   →   notes.txt. The original is still where it was; mv would have taken it.",
    [
        ("Make a folder called music, then list only names that start with m.", "mkdir music\nls -d m*", "music"),
        ("Make an empty file called ideas.txt, then list the names that start with i.", "touch ideas.txt\nls i*", "ideas.txt"),
        ("Make a folder called work with a folder called done inside it, in one command, then list work.",
         "mkdir -p work/done\nls work", "done"),
        ("Make a folder called box, put empty files a.txt and b.txt in it, then list it.",
         "mkdir box\ntouch box/a.txt box/b.txt\nls box", ["a.txt", "b.txt"]),
        ("Copy notes.txt to copy.txt, then print the first line of copy.txt.", "cp notes.txt copy.txt\nhead -n 1 copy.txt", NOTES[0]),
        ("Copy animals.txt to zoo.txt, then list both by name, animals.txt first.", "cp animals.txt zoo.txt\nls animals.txt zoo.txt",
         ["animals.txt", "zoo.txt"]),
        ("Copy the whole recipes folder to cookbook, then list cookbook.", "cp -r recipes cookbook\nls cookbook", in_folder("recipes")),
        ("Copy every .jpg in photos into a new folder called jpgs, then list it.", "mkdir jpgs\ncp photos/*.jpg jpgs\nls jpgs",
         [n for n in in_folder("photos") if n.endswith(".jpg")]),
        ("Rename notes.txt to todo.txt, then list every .txt file.", "mv notes.txt todo.txt\nls *.txt",
         sorted(["todo.txt", *(n for n in TOP if n.endswith(".txt") and n != "notes.txt")])),
        ("Rename photos/cat.png to photos/kitten.png, then list photos.", "mv photos/cat.png photos/kitten.png\nls photos",
         sorted(["kitten.png", *(n for n in in_folder("photos") if n != "cat.png")])),
        ("Move numbers.txt into recipes, then list recipes.", "mv numbers.txt recipes\nls recipes",
         sorted(["numbers.txt", *in_folder("recipes")])),
        ("Rename the photos folder to pictures, then list pictures.", "mv photos pictures\nls pictures", in_folder("photos")),
        ("Rename apple pie.txt in recipes to pie.txt, then list recipes. Mind the space.",
         'mv "recipes/apple pie.txt" recipes/pie.txt\nls recipes', ["bread.txt", "pie.txt", "soup.txt"]),
        ("Delete numbers.txt, then list every .txt file.", "rm numbers.txt\nls *.txt",
         [n for n in TOP if n.endswith(".txt") and n != "numbers.txt"]),
        ("Delete every .jpg in photos, then list photos.", "rm photos/*.jpg\nls photos",
         [n for n in in_folder("photos") if not n.endswith(".jpg")]),
        ("Delete the recipes folder and everything in it, then list what is left.", "rm -r recipes\nls",
         [n for n in TOP if n != "recipes"]),
        ("Make an empty folder called temp, remove it with the command that only removes empty folders, then list names "
         "starting with s.", "mkdir temp\nrmdir temp\nls s*", ["scores.csv", "server.log"]),
        ("Make a folder called my files, with the space, then list names starting with m.", 'mkdir "my files"\nls -d m*', "my files"),
        ("Make empty files day1.txt to day5.txt with one short command, then list names starting with d.",
         "touch day{1..5}.txt\nls d*", [f"day{i}.txt" for i in range(1, 6)]),
        ("Copy scores.csv to scores.csv.bak, using braces so scores.csv is typed once, then list names starting with sc.",
         "cp scores.csv{,.bak}\nls sc*", ["scores.csv", "scores.csv.bak"]),
    ])

_ERR = [x for x in LOG if x.split()[3] in ("403", "404", "500")]

REDIRECT = make_page(
    10, "intermediate", "redirect", "Sending output to files",
    "> puts a command's output into a file, wiping what was there; >> adds to the end instead. Error messages travel "
    "separately, as stream 2, so 2> catches them and 2>/dev/null throws them away.",
    'echo "one" > log.txt\necho "two" >> log.txt\ncat log.txt   →   one, then two. A second > would have left only two.',
    [
        ("Write hello into a new file called hi.txt, then print the file.", 'echo "hello" > hi.txt\ncat hi.txt', "hello"),
        ("Write first and then second into out.txt, on two lines, then print the file.",
         'echo "first" > out.txt\necho "second" >> out.txt\ncat out.txt', ["first", "second"]),
        ("Write old into out.txt, then replace it with new, then print the file.",
         'echo "old" > out.txt\necho "new" > out.txt\ncat out.txt', "new"),
        ("Add the line parrot to the end of animals.txt, then print its last two lines.",
         'echo "parrot" >> animals.txt\ntail -n 2 animals.txt', [ANIMALS[-1], "parrot"]),
        ("Save the sorted animals into sorted.txt, then print its first 3 lines.",
         "sort animals.txt > sorted.txt\nhead -n 3 sorted.txt", sorted(ANIMALS)[:3]),
        ("Save the lines of server.log that contain 404 into missing.txt, then count its lines: only the number.",
         'grep "404" server.log > missing.txt\nwc -l < missing.txt', sum("404" in x for x in LOG)),
        ("Join bread.txt and soup.txt from recipes into all.txt, then count its lines: only the number.",
         "cat recipes/bread.txt recipes/soup.txt > all.txt\nwc -l < all.txt", 9),
        ("List nothere.txt, throwing the error message away, then print carried on.",
         'ls nothere.txt 2>/dev/null\necho "carried on"', "carried on"),
        ("List animals.txt and nothere.txt together, throwing the error message away, then print done.",
         'ls animals.txt nothere.txt 2>/dev/null\necho "done"', ["animals.txt", "done"]),
        ("List nothere.txt with the error going into errors.txt, then count the lines of errors.txt: only the number.",
         "ls nothere.txt 2> errors.txt\nwc -l < errors.txt", 1),
        ("Empty notes.txt without deleting it, then count its characters: only the number.", "> notes.txt\nwc -c < notes.txt", 0),
        ("Print saved to the screen and also put it in log.txt, using tee, then print log.txt.",
         'echo "saved" | tee log.txt\ncat log.txt', ["saved", "saved"]),
        ("Write the three lines a, b and c into abc.txt with one here-document, then print the file.",
         "cat > abc.txt <<'END'\na\nb\nc\nEND\ncat abc.txt", ["a", "b", "c"]),
        ("Set name to Ana, then use a here-document to print Dear Ana, and Welcome. on two lines, using the variable.",
         'name="Ana"\ncat <<END\nDear $name,\nWelcome.\nEND', ["Dear Ana,", "Welcome."]),
        ("Use a here-document with a quoted end word to print the text $HOME exactly as written.", "cat <<'END'\n$HOME\nEND", "$HOME"),
        ("Count the words in one two three by feeding it in with <<<: only the number.", 'wc -w <<< "one two three"', 3),
        ("Sort numbers.txt as numbers and save the result back into numbers.txt itself, then print the first line.",
         "sort -n -o numbers.txt numbers.txt\nhead -n 1 numbers.txt", min(NUMBERS)),
        ("Put the first line of animals.txt and the last line of numbers.txt into mix.txt with one { } group, then print it.",
         "{ head -n 1 animals.txt; tail -n 1 numbers.txt; } > mix.txt\ncat mix.txt", [ANIMALS[0], NUMBERS[-1]]),
        ("Send the word oops to the error stream, and catch it in err.txt by redirecting a { } group, then print err.txt.",
         '{ echo "oops" >&2; } 2> err.txt\ncat err.txt', "oops"),
        ("List animals.txt and nothere.txt, sending both the names and the error into all.txt, then count its lines: only "
         "the number.", "ls animals.txt nothere.txt > all.txt 2>&1\nwc -l < all.txt", 2),
    ])


def _col(rows, *which):
    return [",".join(str(r[i]) for i in which) for r in rows]


CUT = make_page(
    11, "intermediate", "cut", "Taking columns",
    "`cut` keeps part of every line: -d says what separates the columns, -f which ones to keep, and -c counts characters "
    "instead. `tr` swaps or deletes single characters across the whole input.",
    "cut -d , -f 1 scores.csv   →   name, Ana, Ben and so on: the first column, header included.",
    [
        ("Print the first column of scores.csv, header included.", "cut -d , -f 1 scores.csv", ["name", *_col(SCORES, 0)]),
        ("Print the team column of scores.csv, header included.", "cut -d , -f 2 scores.csv", ["team", *_col(SCORES, 1)]),
        ("Print the points column of scores.csv without the header.", "tail -n +2 scores.csv | cut -d , -f 3", _col(SCORES, 2)),
        ("Print name and points from scores.csv, still with a comma between, without the header.",
         "tail -n +2 scores.csv | cut -d , -f 1,3", _col(SCORES, 0, 2)),
        ("Print the time column of server.log.", 'cut -d " " -f 1 server.log', [h[0] for h in HITS]),
        ("Print the path column of server.log, the third one.", 'cut -d " " -f 3 server.log', [h[2] for h in HITS]),
        ("Print each different status in server.log once, in order. Status is column 4.",
         'cut -d " " -f 4 server.log | sort | uniq', sorted({h[3] for h in HITS})),
        ("Print each different team in scores.csv once, in order, without the header.",
         "tail -n +2 scores.csv | cut -d , -f 2 | sort -u", sorted({s[1] for s in SCORES})),
        ("Print the first letter of every animal in animals.txt.", "cut -c 1 animals.txt", [a[0] for a in ANIMALS]),
        ("Print the hour, the first two characters, of the first 4 lines of server.log.", "head -n 4 server.log | cut -c 1-2",
         [x[:2] for x in LOG[:4]]),
        ("Print the highest points in scores.csv.", "tail -n +2 scores.csv | cut -d , -f 3 | sort -n | tail -n 1", max(s[2] for s in SCORES)),
        ("Print the names of the players on team red.", 'grep "red" scores.csv | cut -d , -f 1', [s[0] for s in SCORES if s[1] == "red"]),
        ("Print the text red-green-blue, then keep only the middle color.", 'echo "red-green-blue" | cut -d - -f 2', "green"),
        ("Print everything after the first / in home/ana/music.", 'echo "home/ana/music" | cut -d / -f 2-', "ana/music"),
        ("Print hello in capitals, using tr.", 'echo "hello" | tr a-z A-Z', "HELLO"),
        ("Print recipes/bread.txt in capitals.", "tr a-z A-Z < recipes/bread.txt", [x.upper() for x in lines("recipes/bread.txt")]),
        ("Print a,b,c with every comma turned into a new line.", 'echo "a,b,c" | tr "," "\\n"', ["a", "b", "c"]),
        ("Print 1,234,567 with the commas deleted.", 'echo "1,234,567" | tr -d ","', "1234567"),
        ("Print a    b with its run of spaces squeezed into one.", 'echo "a    b" | tr -s " "', "a b"),
        ("Print recipes/bread.txt as one line with commas between, using paste.", "paste -sd , recipes/bread.txt",
         ",".join(lines("recipes/bread.txt"))),
    ])

SUBST = make_page(
    12, "intermediate", "subst", "Using a command's output",
    "$( ) runs a command and puts what it printed right there in the line. That is how a script remembers an answer: keep "
    "it in a variable, then use it as many times as you like.",
    'n=$(wc -l < animals.txt)\necho "There are $n animals"   →   There are 10 animals.',
    [(f"Print {b}N{a}, where N is the number of lines in {f}, worked out by the script.",
      f'n=$(wc -l < {f})\necho "{b}$n{a}"', f"{b}{len(lines(f))}{a}")
     for f, b, a in (("animals.txt", "There are ", " animals"), ("notes.txt", "", " things to do"), ("server.log", "Requests: ", ""),
                     ("recipes/soup.txt", "Soup needs ", " things"))]
    + [
        ("Print Photos: N, where N is the number of files in photos, hidden ones left out.", 'echo "Photos: $(ls photos | wc -l)"', "Photos: 4"),
        ("Print Biggest: N, where N is the largest number in numbers.txt.",
         'big=$(sort -n numbers.txt | tail -n 1)\necho "Biggest: $big"', f"Biggest: {max(NUMBERS)}"),
        ("Print Smallest N, biggest M, for the numbers in numbers.txt.",
         'small=$(sort -n numbers.txt | head -n 1)\nbig=$(sort -n numbers.txt | tail -n 1)\necho "Smallest $small, biggest $big"',
         f"Smallest {min(NUMBERS)}, biggest {max(NUMBERS)}"),
        ("Print First animal: X, using the first line of animals.txt.", 'echo "First animal: $(head -n 1 animals.txt)"', "First animal: cat"),
        ("Print X is top of the list, where X is the first player in scores.csv after the header.",
         'who=$(tail -n +2 scores.csv | head -n 1 | cut -d , -f 1)\necho "$who is top of the list"', "Ana is top of the list"),
        ("Print N failed logins, where N counts the lines of server.log containing 401.",
         'n=$(grep -c "401" server.log)\necho "$n failed logins"', "2 failed logins"),
        ("Work out how many lines animals.txt and notes.txt have together, and print only that number.",
         "a=$(wc -l < animals.txt)\nb=$(wc -l < notes.txt)\necho $(( a + b ))", len(ANIMALS) + len(NOTES)),
        ("Print how many more lines server.log has than notes.txt.", "echo $(( $(wc -l < server.log) - $(wc -l < notes.txt) ))",
         len(LOG) - len(NOTES)),
        ("Print the animals of animals.txt on one line with single spaces, by leaving a substitution unquoted.",
         "echo $(cat animals.txt)", " ".join(ANIMALS)),
        ("Print You are in X, where X is only the last part of the current folder's path, using basename.",
         'echo "You are in $(basename "$PWD")"', "You are in practice"),
        ("Print the folder part of /home/ana/notes.txt, using dirname.", 'dirname "/home/ana/notes.txt"', "/home/ana"),
        ("Print notes, by taking the folder and the .txt off /home/ana/notes.txt with basename.", 'basename "/home/ana/notes.txt" .txt', "notes"),
        ("Print the numbers 1 to 5, one per line, using seq.", "seq 5", [1, 2, 3, 4, 5]),
        ("Print the numbers 10, 20, 30 and 40, one per line, using seq.", "seq 10 10 40", [10, 20, 30, 40]),
        ("Print 1+2+3+4 using seq with a separator.", "seq -s + 4", "1+2+3+4"),
        ("Print the line of animals.txt numbered by the first line of a file you make holding 3.",
         'echo 3 > which.txt\nn=$(cat which.txt)\nhead -n "$n" animals.txt | tail -n 1', ANIMALS[2]),
    ])


def _branch(setup: str, test: str, yes: str, no: str) -> str:
    return f'{setup}if [[ {test} ]]; then\n  echo "{yes}"\nelse\n  echo "{no}"\nfi'


IF = make_page(
    13, "intermediate", "if", "Making decisions",
    "[[ ]] asks a question, and the spaces inside the brackets are required. -f means it is a file, -d a folder, -z empty "
    "text. == compares text, but numbers need -eq -lt -gt, because as text 9 is bigger than 10.",
    'if [[ -f notes.txt ]]; then\n  echo "found"\nelse\n  echo "missing"\nfi   →   found, because the file is there.',
    [(f"Set n to {n}. Print big if it is greater than {k}, otherwise small.", _branch(f"n={n}\n", f"$n -gt {k}", "big", "small"),
      "big" if n > k else "small") for n, k in ((15, 10), (9, 10))]
    + [(f"Set n to {n}. Print even or odd.", f"n={n}\nif (( n % 2 == 0 )); then\n  echo \"even\"\nelse\n  echo \"odd\"\nfi",
        "odd" if n % 2 else "even") for n in (14, 7, 0)]
    + [(f"Print {y} if {f} is a file, otherwise {n}.", _branch("", f"-f {f}", y, n), y if f in F else n)
       for f, y, n in (("notes.txt", "found", "missing"), ("diary.txt", "found", "missing"), ("recipes", "a file", "not a file"))]
    + [(f"Print yes if there is a folder called {d}, otherwise no.", _branch("", f"-d {d}", "yes", "no"),
        "yes" if any(p.startswith(d + "/") for p in F) else "no") for d in ("photos", "music")]
    + [(f"Set answer to {a}. Print go if it is yes, otherwise stop.", _branch(f'answer="{a}"\n', '"$answer" == "yes"', "go", "stop"),
        "go" if a == "yes" else "stop") for a in ("yes", "Yes")]
    + [
        ("Set name to nothing at all. Print no name if it is empty, otherwise print the name.",
         'name=""\nif [[ -z "$name" ]]; then\n  echo "no name"\nelse\n  echo "$name"\nfi', "no name"),
        ("Set file to photo.jpg. Print picture if it ends in .jpg, otherwise other.",
         _branch('file="photo.jpg"\n', '"$file" == *.jpg', "picture", "other"), "picture"),
        ("Set age to 25. Print fits if it is at least 18 and under 30, otherwise no.",
         _branch("age=25\n", "$age -ge 18 && $age -lt 30", "fits", "no"), "fits"),
        ("Set day to sun. Print weekend if it is sat or sun, otherwise weekday.",
         _branch('day="sun"\n', '"$day" == "sat" || "$day" == "sun"', "weekend", "weekday"), "weekend"),
        ("Set score to 72. Print A for 90 or more, B for 70 or more, otherwise C.",
         'score=72\nif [[ $score -ge 90 ]]; then\n  echo "A"\nelif [[ $score -ge 70 ]]; then\n  echo "B"\nelse\n  echo "C"\nfi', "B"),
        ("Print has todos if notes.txt contains TODO, otherwise clear, using grep -q as the test.",
         'if grep -q "TODO" notes.txt; then\n  echo "has todos"\nelse\n  echo "clear"\nfi', "has todos"),
        ("Print long if notes.txt has more than 5 lines, otherwise short.",
         _branch("", "$(wc -l < notes.txt) -gt 5", "long", "short"), "long" if len(NOTES) > 5 else "short"),
        ("Print ready if there is no file called lock.txt, otherwise wait, using ! in the test.",
         _branch("", "! -e lock.txt", "ready", "wait"), "ready"),
    ])

PAGES_1 = (ECHO, VAR, MATH, LS, HEAD, GREP, WC, SORT, FILES, REDIRECT, CUT, SUBST, IF)
