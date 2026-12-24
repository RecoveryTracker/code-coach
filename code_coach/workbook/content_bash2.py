"""The Bash book, pages 14-25: loops, text surgery, then the tools that make Bash worth knowing.

Same rules as content_bash.py: `expect` is worked out in Python, and the tests run every script.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict

from code_coach.workbook import Page
from code_coach.workbook.content_bash import (
    ANIMALS, F, HITS, LOG, NOTES, NUMBERS, PAGES_1, SCORES, TOP, in_folder, lines, make_page)

FOR = make_page(
    14, "intermediate", "for", "Loops over a list",
    "`for x in ...` runs the lines between do and done once per item. The items can be words, a range like {1..5}, or a "
    "pattern that turns into file names. Quote \"$x\" inside, or a name with a space falls apart.",
    'for f in photos/*.jpg; do\n  echo "$f"\ndone   →   photos/beach.jpg, photos/dog.jpg, photos/sunset.jpg.',
    [(f"Loop over the words {' '.join(w)} and print each on its own line.", f'for w in {" ".join(w)}; do\n  echo "$w"\ndone', list(w))
     for w in (("red", "green", "blue"), ("up", "down"))]
    + [(f"Print the numbers {a} to {b}, one per line, with a loop.", f'for i in {{{a}..{b}}}; do\n  echo "$i"\ndone', list(range(a, b + 1)))
       for a, b in ((1, 5), (8, 12))]
    + [(f"Print {k} times each number from 1 to {n}, one per line.", f"for i in {{1..{n}}}; do\n  echo $(( i * {k} ))\ndone",
        [i * k for i in range(1, n + 1)]) for k, n in ((3, 5), (7, 4))]
    + [(f"Add up the numbers 1 to {n} with a loop and print only the total.",
        f"total=0\nfor i in {{1..{n}}}; do\n  (( total += i ))\ndone\necho \"$total\"", sum(range(n + 1))) for n in (10, 50)]
    + [
        ("Count down from 5 to 1, one per line, then print liftoff.", 'for i in {5..1}; do\n  echo "$i"\ndone\necho "liftoff"', [5, 4, 3, 2, 1, "liftoff"]),
        ("Print the even numbers from 2 to 10, one per line, using a range with a step.", 'for i in {2..10..2}; do\n  echo "$i"\ndone', [2, 4, 6, 8, 10]),
        ("Loop over every file in recipes and print its name with the folder in front. One name has a space.",
         'for f in recipes/*; do\n  echo "$f"\ndone', ["recipes/" + n for n in in_folder("recipes")]),
        ("For every file in recipes, print its number of lines and nothing else.", 'for f in recipes/*; do\n  wc -l < "$f"\ndone',
         [len(lines("recipes/" + n)) for n in in_folder("recipes")]),
        ("For every .txt file in the practice folder, print a line like animals.txt: 10, with its number of lines.",
         'for f in *.txt; do\n  echo "$f: $(wc -l < "$f")"\ndone', [f"{n}: {len(lines(n))}" for n in TOP if n.endswith(".txt")]),
        ("For every file in recipes, print its first line.", 'for f in recipes/*; do\n  head -n 1 "$f"\ndone',
         [lines("recipes/" + n)[0] for n in in_folder("recipes")]),
        ("Copy every .txt file in the practice folder to the same name with .bak on the end, then list the .bak files.",
         'for f in *.txt; do\n  cp "$f" "$f.bak"\ndone\nls *.bak', [n + ".bak" for n in TOP if n.endswith(".txt")]),
        ("Loop over everything in the practice folder and print only the names that are folders.",
         'for f in *; do\n  if [[ -d "$f" ]]; then\n    echo "$f"\n  fi\ndone', ["photos", "recipes"]),
        ("Loop from 1 to 10 but skip multiples of 3 with continue, printing the rest one per line.",
         'for i in {1..10}; do\n  if (( i % 3 == 0 )); then\n    continue\n  fi\n  echo "$i"\ndone', [i for i in range(1, 11) if i % 3]),
        ("Loop over red green blue white and stop with break when you reach blue, printing the ones before it.",
         'for c in red green blue white; do\n  if [[ "$c" == "blue" ]]; then\n    break\n  fi\n  echo "$c"\ndone', ["red", "green"]),
        ("Print every pair of a letter from a b and a number from 1 2 3, like a1, one per line, with two loops.",
         'for x in a b; do\n  for n in 1 2 3; do\n    echo "$x$n"\n  done\ndone', [x + str(n) for x in "ab" for n in (1, 2, 3)]),
        ("Set n to 4, then print 1 to n, one per line, with the for (( ; ; )) kind of loop.",
         'n=4\nfor (( i = 1; i <= n; i++ )); do\n  echo "$i"\ndone', [1, 2, 3, 4]),
    ])

WHILE = make_page(
    15, "intermediate", "while", "Loops until something changes",
    "`while` repeats as long as its test holds. Its best use is `while read -r line`, which walks through a file fed in "
    "with < after done. Set IFS to split each line into named pieces at the same time.",
    'while read -r line; do\n  echo "* $line"\ndone < notes.txt   →   every note with a star in front.',
    [(f"Start n at {a} and double it while it is under {b}, printing it each time before doubling.",
      f'n={a}\nwhile (( n < {b} )); do\n  echo "$n"\n  (( n *= 2 ))\ndone', [a * 2 ** k for k in range(20) if a * 2 ** k < b])
     for a, b in ((1, 20), (3, 50))]
    + [(f"Count down from {n} to 1 with while, one per line.", f'n={n}\nwhile (( n > 0 )); do\n  echo "$n"\n  (( n-- ))\ndone', list(range(n, 0, -1)))
       for n in (3, 6)]
    + [(f"Count from 1 to {n} with until, one per line.", f'i=1\nuntil (( i > {n} )); do\n  echo "$i"\n  (( i++ ))\ndone', list(range(1, n + 1)))
       for n in (4, 7)]
    + [(f"Read {f} line by line and print each line with {b.strip()} and a space in front.",
        f'while read -r line; do\n  echo "{b}$line"\ndone < {f}', [b + x for x in lines(f)])
       for f, b in (("recipes/bread.txt", "- "), ("notes.txt", "* "))]
    + [
        ("Read recipes/soup.txt line by line and number the lines like 1. onion.",
         'n=1\nwhile read -r line; do\n  echo "$n. $line"\n  (( n++ ))\ndone < recipes/soup.txt',
         [f"{i}. {x}" for i, x in enumerate(lines("recipes/soup.txt"), 1)]),
        ("Read numbers.txt line by line, add the numbers up, and print only the total.",
         'total=0\nwhile read -r n; do\n  (( total += n ))\ndone < numbers.txt\necho "$total"', sum(NUMBERS)),
        ("Read numbers.txt line by line and print only the numbers above 20.",
         'while read -r n; do\n  if (( n > 20 )); then\n    echo "$n"\n  fi\ndone < numbers.txt', [n for n in NUMBERS if n > 20]),
        ("Find the largest number in numbers.txt with a loop and no sorting, and print it.",
         'big=0\nwhile read -r n; do\n  if (( n > big )); then\n    big=$n\n  fi\ndone < numbers.txt\necho "$big"', max(NUMBERS)),
        ("Read scores.csv with IFS set to a comma, skipping the header, and print lines like Ana has 12.",
         'tail -n +2 scores.csv | while IFS=, read -r name team points; do\n  echo "$name has $points"\ndone', [f"{n} has {p}" for n, _, p in SCORES]),
        ("Read scores.csv with IFS set to a comma, skipping the header, and print the names with 10 points or more.",
         'tail -n +2 scores.csv | while IFS=, read -r name team points; do\n  if (( points >= 10 )); then\n    echo "$name"\n  fi\ndone',
         [n for n, _, p in SCORES if p >= 10]),
        ("Read server.log into time, method, path, status and ms, and print the time and path of each POST.",
         'while read -r time method path status ms; do\n  if [[ "$method" == "POST" ]]; then\n    echo "$time $path"\n  fi\ndone < server.log',
         [f"{t} {p}" for t, m, p, _, _ in HITS if m == "POST"]),
        ("Read server.log and print the path of the first line whose status is 500, then stop with break.",
         'while read -r time method path status ms; do\n  if [[ "$status" == "500" ]]; then\n    echo "$path"\n    break\n  fi\ndone < server.log', "/order"),
        ("Start a at 48 and b at 18. While b is not 0, set a to b and b to the remainder of a by b, then print a.",
         'a=48\nb=18\nwhile (( b != 0 )); do\n  r=$(( a % b ))\n  a=$b\n  b=$r\ndone\necho "$a"', 6),
        ("Start n at 6. Until it reaches 1, print it, then halve it if even or make it 3n+1 if odd. Finish by printing 1.",
         'n=6\nwhile (( n != 1 )); do\n  echo "$n"\n  if (( n % 2 == 0 )); then\n    (( n /= 2 ))\n  else\n    (( n = 3 * n + 1 ))\n  fi\ndone\necho "$n"',
         [6, 3, 10, 5, 16, 8, 4, 2, 1]),
        ("Count the lines of animals.txt that are cat with a loop, and print only the count, after the loop ends.",
         'n=0\nwhile read -r a; do\n  if [[ "$a" == "cat" ]]; then\n    (( n++ ))\n  fi\ndone < animals.txt\necho "$n"', ANIMALS.count("cat")),
        ("Read the first line of notes.txt into first and the second into second with two reads in one { } group, then "
         "print second and then first.", '{\n  read -r first\n  read -r second\n} < notes.txt\necho "$second"\necho "$first"', [NOTES[1], NOTES[0]]),
    ])


def _p(setup: str, value: str, ask: str, expr: str, expect) -> tuple:
    return (f"Set {setup} to {value}, then {ask}.", f'{setup}="{value}"\necho "{expr}"', expect)


PARAM = make_page(
    16, "intermediate", "param", "Changing text with ${ }",
    "Inside ${ } a variable can be trimmed and changed without starting another program. # cuts from the front and % from "
    "the back (they sit on either side of $ on a US keyboard), doubled they cut as much as they can, and / replaces.",
    'f="photo.jpg"\necho "${f%.jpg}.png"   →   photo.png: the ending cut off, and a new one written after it.',
    [
        _p("word", "practice", "print how many characters it has", "${#word}", len("practice")),
        _p("word", "terminal", "print how many characters it has", "${#word}", len("terminal")),
        _p("f", "photo.jpg", "print it without the .jpg", "${f%.jpg}", "photo"),
        _p("f", "song.mp3", "print it with .wav in place of .mp3", "${f%.mp3}.wav", "song.wav"),
        _p("path", "/home/ana/notes.txt", "print only the file name, by cutting up to the last /", "${path##*/}", "notes.txt"),
        _p("path", "/home/ana/notes.txt", "print only the folder, by cutting from the last /", "${path%/*}", "/home/ana"),
        _p("f", "backup.tar.gz", "print only the last ending, gz", "${f##*.}", "gz"),
        _p("f", "backup.tar.gz", "print it without both endings", "${f%%.*}", "backup"),
        _p("url", "https://example.com", "print it without the https:// in front", "${url#https://}", "example.com"),
        _p("s", "one two one", "print it with the first one replaced by 1", "${s/one/1}", "1 two one"),
        _p("s", "one two one", "print it with every one replaced by 1", "${s//one/1}", "1 two 1"),
        _p("s", "a-b-c-d", "print it with every - removed", "${s//-/}", "abcd"),
        _p("s", "my holiday photo", "print it with every space turned into _", "${s// /_}", "my_holiday_photo"),
        _p("name", "ana", "print it in capitals", "${name^^}", "ANA"),
        _p("name", "ben", "print it with only the first letter a capital", "${name^}", "Ben"),
        _p("shout", "STOP", "print it in small letters", "${shout,,}", "stop"),
        _p("s", "abcdefgh", "print its first three characters", "${s:0:3}", "abc"),
        _p("s", "abcdefgh", "print its last two characters", "${s: -2}", "gh"),
        ("Without setting a variable called color, print it with blue as the fallback.", 'echo "${color:-blue}"', "blue"),
        ("Rename every .jpg in photos to end in .jpeg with a loop, then list photos.",
         'for f in photos/*.jpg; do\n  mv "$f" "${f%.jpg}.jpeg"\ndone\nls photos',
         sorted(n.replace(".jpg", ".jpeg") for n in in_folder("photos"))),
    ])


def _case(var: str, value: str, arms: list[tuple[str, str]]) -> str:
    body = "\n".join(f'  {pattern}) echo "{word}" ;;' for pattern, word in arms)
    return f'{var}="{value}"\ncase "${var}" in\n{body}\nesac'


_FILE_ARMS = [("*.jpg|*.png", "picture"), ("*.txt", "text"), ("*", "other")]
_ANSWER_ARMS = [("y|yes", "going"), ("n|no", "stopping"), ("*", "please say yes or no")]
_SIGN_ARMS = [("-*", "negative"), ("0", "zero"), ("*", "positive")]
_SIZE_ARMS = [("?", "one character"), ("??", "two characters"), ("*", "longer")]
_FIRST_ARMS = [("[0-9]*", "a digit"), ("[a-z]*", "a small letter"), ("*", "something else")]


def _ask_case(var, value, sentence, arms, expect):
    return (f"Set {var} to {value}. With case, {sentence}.", _case(var, value, arms), expect)


CASE = make_page(
    17, "intermediate", "case", "Choosing with case",
    "`case` compares one value with a list of patterns and runs the first that fits. The patterns are the ones file names "
    "use, | means or, * catches everything else, and ;; ends each choice.",
    'case "$f" in\n  *.txt) echo "text" ;;\n  *) echo "other" ;;\nesac   →   text when f is notes.txt, other when it is cat.png.',
    [_ask_case("f", v, "print picture for a name ending .jpg or .png, text for .txt, and other for anything else", _FILE_ARMS, e)
     for v, e in (("beach.jpg", "picture"), ("cat.png", "picture"), ("notes.txt", "text"), ("server.log", "other"))]
    + [_ask_case("answer", v, "print going for y or yes, stopping for n or no, and please say yes or no for the rest", _ANSWER_ARMS, e)
       for v, e in (("yes", "going"), ("n", "stopping"), ("maybe", "please say yes or no"))]
    + [_ask_case("n", v, "print negative if it starts with -, zero for 0, and positive for the rest", _SIGN_ARMS, e)
       for v, e in (("-5", "negative"), ("0", "zero"), ("12", "positive"))]
    + [_ask_case("s", v, "print one character, two characters or longer, using ? patterns", _SIZE_ARMS, e)
       for v, e in (("a", "one character"), ("ok", "two characters"), ("hello", "longer"))]
    + [_ask_case("s", v, "print a digit, a small letter or something else, for what it starts with", _FIRST_ARMS, e)
       for v, e in (("7up", "a digit"), ("apple", "a small letter"), ("?what", "something else"))]
    + [
        ("Loop over 200 404 500 and print ok, not found or server trouble for each, choosing with case.",
         'for s in 200 404 500; do\n  case "$s" in\n    200) echo "ok" ;;\n    404) echo "not found" ;;\n    5*) echo "server trouble" ;;\n  esac\ndone',
         ["ok", "not found", "server trouble"]),
        ("Loop over the files in photos and print jpg or png for each, choosing with case.",
         'for f in photos/*; do\n  case "$f" in\n    *.jpg) echo "jpg" ;;\n    *.png) echo "png" ;;\n  esac\ndone', [n[-3:] for n in in_folder("photos")]),
        ("Count the pictures (.jpg or .png) in photos with a loop and case, and print only the count.",
         'n=0\nfor f in photos/*; do\n  case "$f" in\n    *.jpg|*.png) (( n++ )) ;;\n  esac\ndone\necho "$n"', 4),
        ("Loop over sat mon sun and print rest for sat and sun, work for the others, choosing with case.",
         'for d in sat mon sun; do\n  case "$d" in\n    sat|sun) echo "rest" ;;\n    *) echo "work" ;;\n  esac\ndone', ["rest", "work", "rest"]),
    ])

# ── Advanced ─────────────────────────────────────────────────

FUNC = make_page(
    18, "advanced", "func", "Functions",
    "A function is a small command of your own. What you pass it arrives as $1, $2 and so on, $# is how many there were, "
    'and "$@" is all of them, kept whole. It gives text back by printing it, and yes or no with return.',
    'greet() {\n  echo "Hello, $1"\n}\ngreet Ana   →   Hello, Ana. You call it like any command: no brackets, no commas.',
    [(f"Write greet, which prints Hello, NAME for the name it is given, and call it with {n}.", f'greet() {{\n  echo "Hello, $1"\n}}\ngreet "{n}"', f"Hello, {n}")
     for n in ("Ana", "Mary Ann")]
    + [(f"Write add, which prints the sum of its two arguments, and call it with {a} and {b}.", f"add() {{\n  echo $(( $1 + $2 ))\n}}\nadd {a} {b}", a + b)
       for a, b in ((3, 4), (20, 35))]
    + [(f"Write count, which prints how many arguments it got, and call it with {len(w)} words: {' '.join(w)}.",
        f'count() {{\n  echo "$#"\n}}\ncount {" ".join(w)}', len(w)) for w in (("a", "b", "c"), ("one", "two", "three", "four", "five"))]
    + [(f"Write biggest, which prints the larger of two numbers, and call it with {a} and {b}.",
        f"biggest() {{\n  if (( $1 > $2 )); then\n    echo \"$1\"\n  else\n    echo \"$2\"\n  fi\n}}\nbiggest {a} {b}", max(a, b))
       for a, b in ((8, 12), (30, 9))]
    + [
        ("Write each, which prints its arguments one per line, and call it with red, dark blue (one argument) and green.",
         'each() {\n  for a in "$@"; do\n    echo "$a"\n  done\n}\neach red "dark blue" green', ["red", "dark blue", "green"]),
        ("Write total, which adds up however many numbers it is given, and call it with 5 10 15 20.",
         'total() {\n  local sum=0\n  for n in "$@"; do\n    (( sum += n ))\n  done\n  echo "$sum"\n}\ntotal 5 10 15 20', 50),
        ("Write square, keep its answer for 9 in a variable, then print 9 squared is 81 using the variable.",
         'square() {\n  echo $(( $1 * $1 ))\n}\ns=$(square 9)\necho "9 squared is $s"', "9 squared is 81"),
        ("Set x to outside. Write f, which sets its own local x to inside, call it, then print x.",
         'x="outside"\nf() {\n  local x="inside"\n}\nf\necho "$x"', "outside"),
        ("Set x to outside. Write f, which sets x to inside without local, call it, then print x.",
         'x="outside"\nf() {\n  x="inside"\n}\nf\necho "$x"', "inside"),
        ("Write is_even, which succeeds or fails instead of printing, then use it in an if to print even for 10.",
         'is_even() {\n  (( $1 % 2 == 0 ))\n}\nif is_even 10; then\n  echo "even"\nfi', "even"),
        ("Write lines_in, which prints how many lines a file has, and call it on server.log.",
         'lines_in() {\n  wc -l < "$1"\n}\nlines_in server.log', len(LOG)),
        ("Write hi, which greets friend when it is given nothing, and call it with no arguments. It prints Hi, friend.",
         'hi() {\n  local who="${1:-friend}"\n  echo "Hi, $who"\n}\nhi', "Hi, friend"),
        ("Write check, which returns 3, call it, then print the status it left behind.", 'check() {\n  return 3\n}\ncheck\necho "$?"', 3),
        ("Write rest, which drops its first argument with shift and prints the others on one line, and call it with a b c d.",
         'rest() {\n  shift\n  echo "$*"\n}\nrest a b c d', "b c d"),
        ("Write factorial, which calls itself, and print the factorial of 6.",
         'factorial() {\n  if (( $1 <= 1 )); then\n    echo 1\n  else\n    echo $(( $1 * $(factorial $(( $1 - 1 ))) ))\n  fi\n}\nfactorial 6', 720),
        ("Write upper, which turns whatever is piped into it into capitals, and pipe recipes/bread.txt through it.",
         "upper() {\n  tr a-z A-Z\n}\nupper < recipes/bread.txt", [x.upper() for x in lines("recipes/bread.txt")]),
    ])

_PETS = ["cat", "dog", "sea horse", "owl"]
_SET = 'pets=(cat dog "sea horse" owl)\n'
_WITH = "Make an array pets holding cat, dog, sea horse and owl. "
_AGES = 'declare -A age=([ana]=30 [ben]=24 [cleo]=41)\n'
_WITH_AGES = "Make a map age with ana 30, ben 24 and cleo 41. "

ARRAY = make_page(
    19, "advanced", "array", "Arrays",
    'An array holds several values, counted from 0. "${a[@]}" is all of them, each kept whole even with spaces in it, and '
    "${#a[@]} is how many. With `declare -A` the places have names instead of numbers.",
    'a=(red green "dark blue")\necho "${a[2]} ${#a[@]}"   →   dark blue 3. Plain $a would only ever give you the first one.',
    [
        (_WITH + "Print the first one.", _SET + 'echo "${pets[0]}"', _PETS[0]),
        (_WITH + "Print the third one.", _SET + 'echo "${pets[2]}"', _PETS[2]),
        (_WITH + "Print the last one, counting from the end.", _SET + 'echo "${pets[-1]}"', _PETS[-1]),
        (_WITH + "Print how many there are.", _SET + 'echo "${#pets[@]}"', len(_PETS)),
        (_WITH + "Print each on its own line.", _SET + 'for p in "${pets[@]}"; do\n  echo "$p"\ndone', _PETS),
        (_WITH + "Add fox to the end, then print how many there are and then the last one.", _SET + 'pets+=(fox)\necho "${#pets[@]}"\necho "${pets[-1]}"', [5, "fox"]),
        (_WITH + "Change dog to puppy, then print them all on one line.", _SET + 'pets[1]="puppy"\necho "${pets[@]}"', "cat puppy sea horse owl"),
        (_WITH + "Print the middle two, one per line, by taking a slice.", _SET + 'for p in "${pets[@]:1:2}"; do\n  echo "$p"\ndone', _PETS[1:3]),
        (_WITH + "Print each with its position, like 0 cat.", _SET + 'for i in "${!pets[@]}"; do\n  echo "$i ${pets[i]}"\ndone', [f"{i} {p}" for i, p in enumerate(_PETS)]),
        (_WITH + "Remove the first one with unset, then print how many are left.", _SET + "unset 'pets[0]'\necho \"${#pets[@]}\"", 3),
        ("Read the lines of animals.txt into an array with mapfile, then print how many it holds and the fourth one.",
         'mapfile -t a < animals.txt\necho "${#a[@]}"\necho "${a[3]}"', [len(ANIMALS), ANIMALS[3]]),
        ("Put the files in recipes into an array, then print how many there are.", 'f=(recipes/*)\necho "${#f[@]}"', 3),
        ("Split a,b,c,d at the commas into an array with read -a, then print the third piece.", 'IFS=, read -ra p <<< "a,b,c,d"\necho "${p[2]}"', "c"),
        ("Make an array n of 4 8 15 16 23 42, add them up in a loop, and print only the total.",
         'n=(4 8 15 16 23 42)\nsum=0\nfor x in "${n[@]}"; do\n  (( sum += x ))\ndone\necho "$sum"', 108),
        (_WITH_AGES + "Print the age of ben.", _AGES + 'echo "${age[ben]}"', 24),
        (_WITH_AGES + "Add dev with 19, then print how many people there are.", _AGES + 'age[dev]=19\necho "${#age[@]}"', 4),
        (_WITH_AGES + "Print lines like ana is 30, in alphabetical order.", _AGES + 'for k in "${!age[@]}"; do\n  echo "$k is ${age[$k]}"\ndone | sort',
         ["ana is 30", "ben is 24", "cleo is 41"]),
        (_WITH_AGES + "Print yes if there is an entry for eli, otherwise no.", _AGES + 'if [[ -v age[eli] ]]; then\n  echo "yes"\nelse\n  echo "no"\nfi', "no"),
        ("Count each animal in animals.txt with a map and a loop, then print lines like bee 1, in alphabetical order.",
         'declare -A n\nwhile read -r a; do\n  n[$a]=$(( ${n[$a]:-0} + 1 ))\ndone < animals.txt\nfor k in "${!n[@]}"; do\n  echo "$k ${n[$k]}"\ndone | sort',
         [f"{k} {v}" for k, v in sorted(Counter(ANIMALS).items())]),
        ("Print the animals of animals.txt in reverse order, using an array and a loop that counts down.",
         'mapfile -t a < animals.txt\nfor (( i = ${#a[@]} - 1; i >= 0; i-- )); do\n  echo "${a[i]}"\ndone', ANIMALS[::-1]),
    ])

SED = make_page(
    20, "advanced", "sed", "Editing with sed",
    "`sed` edits text as it flows past. s/old/new/ replaces the first match on each line and a g on the end replaces them "
    "all. A number or a /pattern/ in front picks the lines, d deletes them, and -n with p prints only those.",
    "sed 's/cat/tiger/' animals.txt   →   the list with tigers. The file itself does not change unless you add -i.",
    [
        ("Print animals.txt with cat changed to tiger.", "sed 's/cat/tiger/' animals.txt", [a.replace("cat", "tiger") for a in ANIMALS]),
        ("Print notes.txt with TODO changed to DONE.", "sed 's/TODO/DONE/' notes.txt", [x.replace("TODO", "DONE") for x in NOTES]),
        ("Print the text a-b-c with only the first - changed to +.", "echo \"a-b-c\" | sed 's/-/+/'", "a+b-c"),
        ("Print the text a-b-c with every - changed to +.", "echo \"a-b-c\" | sed 's/-/+/g'", "a+b+c"),
        ("Print scores.csv with every comma changed to a space.", "sed 's/,/ /g' scores.csv", [x.replace(",", " ") for x in lines("scores.csv")]),
        ("Print notes.txt with todo removed from the start of a line, colon and space too, in capitals or not.", "sed 's/^todo: //I' notes.txt",
         [re.sub("(?i)^todo: ", "", x) for x in NOTES]),
        ("Print scores.csv without its first line, using sed.", "sed '1d' scores.csv", lines("scores.csv")[1:]),
        ("Print notes.txt without the lines that contain TODO, using sed.", "sed '/TODO/d' notes.txt", [x for x in NOTES if "TODO" not in x]),
        ("Print animals.txt without its last line, using sed.", "sed '$d' animals.txt", ANIMALS[:-1]),
        ("Print only line 4 of server.log, using sed.", "sed -n '4p' server.log", LOG[3]),
        ("Print lines 2 to 4 of notes.txt, using sed.", "sed -n '2,4p' notes.txt", NOTES[1:4]),
        ("Print recipes/bread.txt with - and a space in front of every line, using sed.", "sed 's/^/- /' recipes/bread.txt", ["- " + x for x in lines("recipes/bread.txt")]),
        ("Print recipes/bread.txt with ! on the end of every line, using sed.", "sed 's/$/!/' recipes/bread.txt", [x + "!" for x in lines("recipes/bread.txt")]),
        ("Print the path /home/ana/x with /home changed to /users, using a separator other than / in sed.", "echo \"/home/ana/x\" | sed 's|/home|/users|'", "/users/ana/x"),
        ("Print the text room 101 floor 7 with every run of digits changed to #.", "echo \"room 101 floor 7\" | sed -E 's/[0-9]+/#/g'", "room # floor #"),
        ("Print the text Lovelace, Ada as Ada Lovelace, by capturing both names.", "echo \"Lovelace, Ada\" | sed -E 's/(.*), (.*)/\\2 \\1/'", "Ada Lovelace"),
        ("Print recipes/bread.txt with every line in square brackets, using & for what matched.", "sed 's/.*/[&]/' recipes/bread.txt", [f"[{x}]" for x in lines("recipes/bread.txt")]),
        ("Change dog to wolf inside animals.txt itself, then print its first two lines.", "sed -i 's/dog/wolf/' animals.txt\nhead -n 2 animals.txt", ["cat", "wolf"]),
        ("Print server.log with GET changed to get, but only on lines that contain /home.", "sed '/\\/home/s/GET/get/' server.log",
         [x.replace("GET", "get") if "/home" in x else x for x in LOG]),
        ("Set new to lion, then print animals.txt with cat changed to it. Mind which quotes let a variable through.", 'new="lion"\nsed "s/cat/$new/" animals.txt',
         [a.replace("cat", "lion") for a in ANIMALS]),
    ])

_TEAMS: dict[str, int] = defaultdict(int)
for _name, _team, _points in SCORES:
    _TEAMS[_team] += _points
_PATHS = Counter(h[2] for h in HITS)

AWK = make_page(
    21, "advanced", "awk", "Columns and sums with awk",
    "`awk` splits every line into $1, $2 and so on, and runs your { } on each. A test in front picks the lines, -F sets "
    "the separator, NR is the line number, and END { } runs once after the last line: the place for totals.",
    "awk '{ sum += $5 } END { print sum }' server.log   →   249, the milliseconds column added up.",
    [
        ("Print the path column, the third, of server.log, using awk.", "awk '{ print $3 }' server.log", [h[2] for h in HITS]),
        ("Print the status and then the path of every line of server.log, with a space between.", "awk '{ print $4, $3 }' server.log", [f"{h[3]} {h[2]}" for h in HITS]),
        ("Print the names in scores.csv, header included, using awk.", "awk -F , '{ print $1 }' scores.csv", ["name", *(s[0] for s in SCORES)]),
        ("Print the names in scores.csv without the header, using NR.", "awk -F , 'NR > 1 { print $1 }' scores.csv", [s[0] for s in SCORES]),
        ("Print the last word of every line of notes.txt.", "awk '{ print $NF }' notes.txt", [x.split()[-1] for x in NOTES]),
        ("Print how many words each line of notes.txt has.", "awk '{ print NF }' notes.txt", [len(x.split()) for x in NOTES]),
        ("Print the lines of server.log whose fifth column is over 20.", "awk '$5 > 20' server.log", [x for x, h in zip(LOG, HITS) if h[4] > 20]),
        ("Print the paths in server.log whose status is 404.", "awk '$4 == 404 { print $3 }' server.log", [h[2] for h in HITS if h[3] == "404"]),
        ("Print the names in scores.csv with more than 10 points, without the header.", "awk -F , 'NR > 1 && $3 > 10 { print $1 }' scores.csv", [s[0] for s in SCORES if s[2] > 10]),
        ("Print the names of the players on team blue, using awk.", "awk -F , '$2 == \"blue\" { print $1 }' scores.csv", [s[0] for s in SCORES if s[1] == "blue"]),
        ("Print notes.txt with line numbers like 1: Buy milk and eggs.", "awk '{ print NR \": \" $0 }' notes.txt", [f"{i}: {x}" for i, x in enumerate(NOTES, 1)]),
        ("Add up numbers.txt and print only the total, using awk.", "awk '{ sum += $1 } END { print sum }' numbers.txt", sum(NUMBERS)),
        ("Add up all the points in scores.csv and print only the total.", "awk -F , 'NR > 1 { sum += $3 } END { print sum }' scores.csv", sum(s[2] for s in SCORES)),
        ("Print the average milliseconds, column 5, of server.log with two decimals.", "awk '{ sum += $5 } END { printf \"%.2f\\n\", sum / NR }' server.log",
         f"{sum(h[4] for h in HITS) / len(HITS):.2f}"),
        ("Print the largest number in numbers.txt, using awk and no sorting.", "awk '$1 > max { max = $1 } END { print max }' numbers.txt", max(NUMBERS)),
        ("Print the points of each team in scores.csv like blue 34, in alphabetical order.", "awk -F , 'NR > 1 { t[$2] += $3 } END { for (k in t) print k, t[k] }' scores.csv | sort",
         [f"{k} {v}" for k, v in sorted(_TEAMS.items())]),
        ("Count the requests for each path in server.log, like /about 2, in alphabetical order.", "awk '{ n[$3]++ } END { for (k in n) print k, n[k] }' server.log | sort",
         [f"{k} {v}" for k, v in sorted(_PATHS.items())]),
        ("Print each animal in animals.txt once, in the order they first appear, using awk.", "awk '!seen[$0]++' animals.txt", list(dict.fromkeys(ANIMALS))),
        ("Print every second line of animals.txt, starting with line 2.", "awk 'NR % 2 == 0' animals.txt", ANIMALS[1::2]),
        ("Print each player and their points doubled, like Ana 24, without the header.", "awk -F , 'NR > 1 { print $1, $3 * 2 }' scores.csv", [f"{n} {p * 2}" for n, _, p in SCORES]),
    ])

_ALL = sorted("./" + p for p in F)
_FOUND = [p for p in _ALL]

FIND = make_page(
    22, "advanced", "find", "Finding files",
    "`find` walks a folder and everything under it. -name takes a pattern, which must be quoted so Bash leaves it alone, "
    "and -type f means files, d folders. It prints in no promised order, so sort it. -print0 with xargs -0 survives spaces.",
    'find . -name "*.png"   →   ./photos/cat.png. Unlike *.png, it looks in every folder underneath.',
    [
        ("Print every .txt file here and in the folders below, sorted.", 'find . -name "*.txt" | sort', [p for p in _FOUND if p.endswith(".txt")]),
        ("Print every .jpg file here and below, hidden ones included, sorted.", 'find . -name "*.jpg" | sort', [p for p in _FOUND if p.endswith(".jpg")]),
        ("Print every .png file here and below.", 'find . -name "*.png"', [p for p in _FOUND if p.endswith(".png")]),
        ("Print every folder here and below, this one (.) included, sorted.", "find . -type d | sort", [".", "./photos", "./recipes"]),
        ("Print every file, not folder, inside recipes, sorted.", "find recipes -type f | sort", ["recipes/" + n for n in in_folder("recipes")]),
        ("Count every file here and below, hidden ones included.", "find . -type f | wc -l", len(F)),
        ("Print every file directly in this folder, not in the ones below, sorted.", "find . -maxdepth 1 -type f | sort", [p for p in _FOUND if p.count("/") == 1]),
        ("Print every file here and below whose name starts with s, sorted.", 'find . -type f -name "s*" | sort', [p for p in _FOUND if p.split("/")[-1].startswith("s")]),
        ("Print every file inside photos that is not a .jpg.", 'find photos -type f ! -name "*.jpg"', "photos/cat.png"),
        ("Print every .csv or .log file here and below, sorted.", 'find . -name "*.csv" -o -name "*.log" | sort', ["./scores.csv", "./server.log"]),
        ("Make an empty file called blank.txt, then print every empty file here and below.", "touch blank.txt\nfind . -type f -empty", "./blank.txt"),
        ("Make a file called README.md, then find it with a pattern in small letters that ignores capitals.", 'touch README.md\nfind . -iname "readme*"', "./README.md"),
        ("Print the names of the files here and below that contain the word flour, sorted, using find with -exec grep -l.",
         'find . -type f -exec grep -l "flour" {} + | sort', [p for p in _FOUND if "flour" in F[p[2:]]]),
        ("Count the lines of all the .txt files inside recipes together: only the number. One name has a space.",
         'find recipes -name "*.txt" -print0 | xargs -0 cat | wc -l', sum(len(lines("recipes/" + n)) for n in in_folder("recipes"))),
        ("Print only the file name, without folders, of every .txt file inside recipes, sorted.", 'find recipes -name "*.txt" -printf "%f\\n" | sort', in_folder("recipes")),
        ("Delete every .jpg here and below with find, then count the files left in photos, hidden ones included.",
         'find . -name "*.jpg" -delete\nfind photos -type f | wc -l', 1),
        ("Copy every .txt file inside recipes into a new folder called safe using find -exec, then list safe.",
         'mkdir safe\nfind recipes -name "*.txt" -exec cp {} safe \\;\nls safe', in_folder("recipes")),
        ("Turn the words one two three into three lines reading got one and so on, using xargs -n 1.", 'echo "one two three" | xargs -n 1 echo got', ["got one", "got two", "got three"]),
        ("Search every file here and below for the word salt with grep -r, printing only the file names, sorted.", 'grep -rl "salt" . | sort', [p for p in _FOUND if "salt" in F[p[2:]]]),
        ("Loop safely over the files inside recipes with find -print0 and read -d '', printing <name> for each, sorted.",
         "find recipes -type f -print0 | while IFS= read -r -d '' f; do\n  echo \"<$f>\"\ndone | sort", sorted(f"<recipes/{n}>" for n in in_folder("recipes"))),
    ])

EXIT = make_page(
    23, "advanced", "exit", "Success and failure",
    "Every command leaves a number behind in $?: 0 for success, anything else for failure. && runs the next command only "
    "after a success and || only after a failure. `set -e` stops a script at the first failure, `trap` tidies up at the end.",
    'grep -q "TODO" notes.txt && echo "work to do"   →   work to do, because grep found something and so succeeded.',
    [
        ("Run true, then print the status it left behind.", 'true\necho "$?"', 0),
        ("Run false, then print the status it left behind.", 'false\necho "$?"', 1),
        ("Search notes.txt for zebra with grep -q, then print the status it left behind.", 'grep -q "zebra" notes.txt\necho "$?"', 1),
        ("Search notes.txt for bank with grep -q, then print the status it left behind.", 'grep -q "bank" notes.txt\necho "$?"', 0),
        ("Run a command that does not exist, throwing its error away, then print the status it left behind.", 'nosuchcommand 2>/dev/null\necho "$?"', 127),
        ("Make a folder called out and, only if that worked, print made, on one line.", 'mkdir out && echo "made"', "made"),
        ("Try to make a folder called photos, which exists. Throw the error away and print already there if it fails.", 'mkdir photos 2>/dev/null || echo "already there"', "already there"),
        ("Print found if grep -q finds cat in animals.txt, using && and no if.", 'grep -q "cat" animals.txt && echo "found"', "found"),
        ("Print no lion if grep -q cannot find lion in animals.txt, using || and no if.", 'grep -q "lion" animals.txt || echo "no lion"', "no lion"),
        ("Go into recipes and list it, but only list if the going worked.", "cd recipes && ls", in_folder("recipes")),
        ("Run ( exit 4 ) in its own subshell, then print the status it left behind.", '( exit 4 )\necho "$?"', 4),
        ("In a subshell, go into photos and print the folder's own name. Then print the name of the folder you are in.",
         '( cd photos; basename "$PWD" )\nbasename "$PWD"', ["photos", "practice"]),
        ("Print one, then end the script with success, with a line after it that would print two.", 'echo "one"\nexit 0\necho "two"', "one"),
        ("Turn on set -e inside a subshell that prints a, runs false and would print b. After it, print after.",
         '( set -e; echo "a"; false; echo "b" )\necho "after"', ["a", "after"]),
        ("Set a trap that prints cleaning up when the script exits, then print working.", "trap 'echo \"cleaning up\"' EXIT\necho \"working\"", ["working", "cleaning up"]),
        ("Pipe false into true, then print the status. Only the last command of a pipe counts.", 'false | true\necho "$?"', 0),
        ("Turn on pipefail, pipe false into true, then print the status.", 'set -o pipefail\nfalse | true\necho "$?"', 1),
        ("Run false | true | false, then print the status of each part on one line, using PIPESTATUS.", 'false | true | false\necho "${PIPESTATUS[@]}"', "1 0 1"),
        ("Print backup ok if copying notes.txt to notes.bak works, otherwise backup failed, with the copy itself as the test.",
         'if cp notes.txt notes.bak; then\n  echo "backup ok"\nelse\n  echo "backup failed"\nfi', "backup ok"),
        ("Write need, which prints need a name and returns 1 when it gets no argument. Call it with none, then print the "
         "status.", 'need() {\n  if [[ $# -eq 0 ]]; then\n    echo "need a name"\n    return 1\n  fi\n}\nneed\necho "$?"', ["need a name", 1]),
    ])


def _match(value: str, pattern: str, sentence: str) -> tuple:
    return (f"Set s to {value}. Print yes if {sentence}, otherwise no, using =~.",
            f's="{value}"\nif [[ "$s" =~ {pattern} ]]; then\n  echo "yes"\nelse\n  echo "no"\nfi', "yes" if re.search(pattern, value) else "no")


REGEX = make_page(
    24, "advanced", "regex", "Regular expressions",
    "[[ $s =~ pattern ]] tests text against a regular expression, and the pattern must not be quoted. What each ( ) caught "
    "is in BASH_REMATCH, from 1 up. grep -E uses the same patterns on files, and -o prints only the part that matched.",
    '[[ "order-42" =~ ([0-9]+) ]]\necho "${BASH_REMATCH[1]}"   →   42: the digits the brackets caught.',
    [_match(v, "^[0-9]+$", "it is all digits") for v in ("12345", "12a45")]
    + [_match(v, "^[0-9]{4}-[0-9]{2}-[0-9]{2}$", "it looks like a date such as 2026-03-01") for v in ("2026-12-24", "24-12-2026")]
    + [_match(v, r"^[a-z]+@[a-z]+\.com$", "it is small letters, @, small letters and .com") for v in ("ana@example.com", "ana.example.com")]
    + [
        ("Set s to order-42. Capture the number with =~ and print it.", 's="order-42"\nif [[ "$s" =~ ([0-9]+) ]]; then\n  echo "${BASH_REMATCH[1]}"\nfi', 42),
        ("Set t to 09:35. Capture the hour and the minute with =~ and print them on two lines.",
         't="09:35"\nif [[ "$t" =~ ^([0-9]+):([0-9]+)$ ]]; then\n  echo "${BASH_REMATCH[1]}"\n  echo "${BASH_REMATCH[2]}"\nfi', ["09", "35"]),
        ("Set v to v3.12.7. Capture its three numbers with =~ and print them on one line with spaces between.",
         'v="v3.12.7"\nif [[ "$v" =~ ^v([0-9]+)\\.([0-9]+)\\.([0-9]+)$ ]]; then\n  echo "${BASH_REMATCH[1]} ${BASH_REMATCH[2]} ${BASH_REMATCH[3]}"\nfi', "3 12 7"),
        ("Print the lines of animals.txt that are cat or dog, using grep -E.", 'grep -E "^(cat|dog)$" animals.txt', [a for a in ANIMALS if a in ("cat", "dog")]),
        ("Print the lines of numbers.txt with exactly two digits.", 'grep -E "^[0-9]{2}$" numbers.txt', [n for n in NUMBERS if 10 <= n <= 99]),
        ("Print the lines of server.log whose status, after a space, is 4 and two more digits.", 'grep -E " 4[0-9]{2} " server.log', [x for x, h in zip(LOG, HITS) if h[3][0] == "4"]),
        ("Print the lines of notes.txt that start with a capital letter and do not contain TODO.", 'grep -E "^[A-Z]" notes.txt | grep -v "TODO"', [x for x in NOTES if x[0].isupper() and "TODO" not in x]),
        ("Print the lines of animals.txt that have e or o as their second letter.", 'grep -E "^.[eo]" animals.txt', [a for a in ANIMALS if a[1] in "eo"]),
        ("Print only the paths in server.log, each once, sorted, using grep -oE.", 'grep -oE "/[a-z]+" server.log | sort -u', sorted(_PATHS)),
        ("Print only the numbers found in the text 3 cats, 12 dogs, one per line.", 'echo "3 cats, 12 dogs" | grep -oE "[0-9]+"', [3, 12]),
        ("Count the lines of scores.csv that end in a two-digit number.", 'grep -cE ",[0-9]{2}$" scores.csv', sum(10 <= s[2] <= 99 for s in SCORES)),
        ("Print the color words in the text gray, grey, green that are gray or grey, one per line, with one pattern.", 'echo "gray, grey, green" | grep -oE "gr[ae]y"', ["gray", "grey"]),
        ("Print the lines of notes.txt that contain a word of exactly three letters starting with e or r, as whole words.", 'grep -wE "[er][a-z]{2}" notes.txt', [x for x in NOTES if re.search(r"\b[er][a-z]{2}\b", x)]),
        ("Loop over server.log and use =~ to print the time of each line whose status is 5 and two more digits.",
         'while read -r line; do\n  if [[ "$line" =~ ^([0-9:]+)\\ .*\\ 5[0-9][0-9]\\  ]]; then\n    echo "${BASH_REMATCH[1]}"\n  fi\ndone < server.log', [h[0] for h in HITS if h[3][0] == "5"]),
    ])


def _top(counter: Counter, n: int) -> list[str]:
    """`sort | uniq -c | sort -k1,1nr -k2 | head`, with uniq's padding taken off."""
    return [f"{v} {k}" for k, v in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


_TIDY = "awk '{ print $1, $2 }'"
_WORDS = Counter(re.findall("[a-z]+", F["notes.txt"].lower()))
_INGREDIENTS = Counter(x for n in in_folder("recipes") for x in lines("recipes/" + n))

REPORT = make_page(
    25, "advanced", "report", "Whole reports",
    "The point of all of it: small commands joined with | until they answer a real question. The one to know by heart is "
    "sort | uniq -c | sort -rn, which counts anything. Build a pipe one step at a time, looking at each result.",
    "cut -d ' ' -f 4 server.log | sort | uniq -c | sort -rn | head -n 1   →   6 200: the commonest status. (uniq pads its "
    "counts with spaces; awk '{ print $1, $2 }' tidies them.)",
    [
        ("Count each animal in animals.txt and print lines like 3 cat, most first, ties alphabetical, with no padding.",
         f"sort animals.txt | uniq -c | sort -k1,1nr -k2 | {_TIDY}", _top(Counter(ANIMALS), 99)),
        ("Print the commonest animal in animals.txt, only its name.", "sort animals.txt | uniq -c | sort -rn | head -n 1 | awk '{ print $2 }'", "cat"),
        ("Count each status in server.log and print lines like 6 200, most first, ties in order, with no padding.",
         f"awk '{{ print $4 }}' server.log | sort | uniq -c | sort -k1,1nr -k2 | {_TIDY}", _top(Counter(h[3] for h in HITS), 99)),
        ("Print the two most requested paths in server.log like 3 /home, ties alphabetical, with no padding.",
         f"awk '{{ print $3 }}' server.log | sort | uniq -c | sort -k1,1nr -k2 | head -n 2 | {_TIDY}", _top(_PATHS, 2)),
        ("Print the time and path of the slowest request in server.log. Milliseconds are column 5.", "sort -k5,5nr server.log | head -n 1 | awk '{ print $1, $3 }'",
         "{0} {2}".format(*max(HITS, key=lambda h: h[4]))),
        ("Print the three slowest requests in server.log as path and milliseconds, slowest first.", "sort -k5,5nr server.log | head -n 3 | awk '{ print $3, $5 }'",
         [f"{h[2]} {h[4]}" for h in sorted(HITS, key=lambda h: -h[4])[:3]]),
        ("Print the total milliseconds spent on /login in server.log.", "awk '$3 == \"/login\" { sum += $5 } END { print sum }' server.log", sum(h[4] for h in HITS if h[2] == "/login")),
        ("Print what share of the requests in server.log had status 200, like 50%.",
         'ok=$(awk \'$4 == 200\' server.log | wc -l)\nall=$(wc -l < server.log)\necho "$(( 100 * ok / all ))%"', f"{100 * sum(h[3] == '200' for h in HITS) // len(HITS)}%"),
        ("Print the name of the player with the most points in scores.csv.", "tail -n +2 scores.csv | sort -t , -k3,3nr | head -n 1 | cut -d , -f 1", max(SCORES, key=lambda s: s[2])[0]),
        ("Print the players of scores.csv from most points to fewest, like Cleo 20.", "tail -n +2 scores.csv | sort -t , -k3,3nr | awk -F , '{ print $1, $3 }'",
         [f"{s[0]} {s[2]}" for s in sorted(SCORES, key=lambda s: -s[2])]),
        ("Print the winning team in scores.csv with its total, like red 37.", "awk -F , 'NR > 1 { t[$2] += $3 } END { for (k in t) print k, t[k] }' scores.csv | sort -k2,2nr | head -n 1",
         "{} {}".format(*max(_TEAMS.items(), key=lambda kv: kv[1]))),
        ("Print the best player of each team, like blue Hana, in alphabetical order of team.",
         "tail -n +2 scores.csv | sort -t , -k2,2 -k3,3nr | awk -F , '!seen[$2]++ { print $2, $1 }'", [f"{t} {max((s for s in SCORES if s[1] == t), key=lambda s: s[2])[0]}" for t in sorted(_TEAMS)]),
        ("Print the word used most in notes.txt, ignoring capitals, with its count first, like 4 the.",
         f"grep -oE \"[A-Za-z]+\" notes.txt | tr A-Z a-z | sort | uniq -c | sort -k1,1nr -k2 | head -n 1 | {_TIDY}", _top(_WORDS, 1)),
        ("Print every ingredient used in more than one recipe, sorted. The recipes are the files in recipes.", "cat recipes/* | sort | uniq -d", sorted(k for k, v in _INGREDIENTS.items() if v > 1)),
        ("Print the ingredients in recipes/soup.txt that are not in recipes/bread.txt, sorted, using comm and <( ).", "comm -13 <(sort recipes/bread.txt) <(sort recipes/soup.txt)",
         sorted(set(lines("recipes/soup.txt")) - set(lines("recipes/bread.txt")))),
        ("Count the files here and below by ending, hidden ones included, like 4 jpg, most first, ties alphabetical, with no padding.",
         f"find . -type f | sed 's/.*\\.//' | sort | uniq -c | sort -k1,1nr -k2 | {_TIDY}", _top(Counter(p.split(".")[-1] for p in F), 99)),
        ("Print the recipe file with the most lines, only its name without the folder.",
         'for f in recipes/*; do\n  echo "$(wc -l < "$f") ${f##*/}"\ndone | sort -rn | head -n 1 | cut -d " " -f 2-', max(in_folder("recipes"), key=lambda n: len(lines("recipes/" + n)))),
        ("Print each path in server.log that ever failed (status 400 or more), once, sorted.", "awk '$4 >= 400 { print $3 }' server.log | sort -u", sorted({h[2] for h in HITS if int(h[3]) >= 400})),
        ("Print the middle value of numbers.txt when sorted, taking the lower of the two middle ones: line 4 of 8.",
         'n=$(wc -l < numbers.txt)\nsort -n numbers.txt | sed -n "$(( (n + 1) / 2 ))p"', sorted(NUMBERS)[(len(NUMBERS) + 1) // 2 - 1]),
        ("Print the time of every 401 in server.log, all on one line with commas between.", "awk '$4 == 401 { print $1 }' server.log | paste -sd ,",
         ",".join(h[0] for h in HITS if h[3] == "401")),
    ])

BASH_PAGES: tuple[Page, ...] = (*PAGES_1, FOR, WHILE, PARAM, CASE, FUNC, ARRAY, SED, AWK, FIND, EXIT, REGEX, REPORT)
