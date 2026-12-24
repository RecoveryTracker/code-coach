"""Bash to type: the punctuation nobody's fingers know yet - `"$x"`, `${f%.txt}`, `[[ ]]`, `2>/dev/null`.

Every block runs as it stands in the practice folder; `tests/test_bash.py` parses every line with `bash -n`.
"""

from __future__ import annotations

from code_coach.typing.texts import Passage


def _b(text: str, source: str) -> Passage:
    return Passage(text, source)


BASH_LINES: tuple[Passage, ...] = (
    _b('name="Ana"', "no spaces around the ="),
    _b('echo "Hello, $name"', "double quotes fill in the variable"),
    _b("echo 'Costs $5'", "single quotes leave the $ alone"),
    _b("echo $(( 7 * 6 ))", "arithmetic needs double brackets"),
    _b("ls photos/*.jpg", "a pattern that becomes file names"),
    _b("head -n 3 animals.txt", "the first three lines"),
    _b("tail -n +2 scores.csv", "everything after the header"),
    _b('grep -i "todo" notes.txt', "capitals or not"),
    _b("wc -l < animals.txt", "just the number"),
    _b("sort animals.txt | uniq -c | sort -rn", "count anything"),
    _b("cut -d , -f 1 scores.csv", "the first column"),
    _b("mkdir -p work/done", "folders inside folders"),
    _b('cp "my file.txt" backup/', "quotes, because of the space"),
    _b('echo "one more line" >> log.txt', "add, do not replace"),
    _b("ls missing.txt 2>/dev/null", "throw the error away"),
    _b("count=$(ls photos | wc -l)", "keep what a command printed"),
    _b('if [[ -f "$file" ]]; then echo "found"; fi', "spaces inside the brackets"),
    _b('[[ "$n" -gt 10 ]] && echo "big"', "-gt for numbers"),
    _b('for f in *.txt; do echo "$f"; done', "one go per file"),
    _b("for i in {1..5}; do echo $i; done", "a range"),
    _b('while read -r line; do echo "$line"; done < notes.txt', "line by line"),
    _b('echo "${file%.txt}.md"', "swap an ending"),
    _b('echo "${path##*/}"', "only the file name"),
    _b('echo "${name:-friend}"', "a fallback"),
    _b('echo "${word^^}"', "capitals"),
    _b('pets=(cat dog "sea horse")', "an array"),
    _b('echo "${pets[@]}"', "all of it"),
    _b('echo "${#pets[@]}"', "how many"),
    _b("declare -A age=([ana]=30 [ben]=24)", "names instead of numbers"),
    _b("sed 's/cat/tiger/g' animals.txt", "replace every one"),
    _b("awk -F , '{ sum += $3 } END { print sum }' scores.csv", "add up a column"),
    _b('find . -name "*.txt" -type f', "quote the pattern"),
    _b("find . -type f -print0 | xargs -0 wc -l", "safe with spaces"),
    _b("set -euo pipefail", "stop at the first mistake"),
    _b("trap 'rm -f \"$tmp\"' EXIT", "tidy up at the end"),
    _b('[[ "$date" =~ ^[0-9]{4}-[0-9]{2}$ ]]', "a regular expression, not quoted"),
)

BASH_BLOCKS: tuple[Passage, ...] = (
    _b('for f in recipes/*; do\n  lines=$(wc -l < "$f")\n  echo "${f##*/}: $lines"\ndone', "a line per file"),
    _b('greet() {\n  local who="${1:-friend}"\n  echo "Hello, $who"\n}\ngreet "Ana"', "a function with a fallback"),
    _b('total=0\nwhile read -r n; do\n  (( total += n ))\ndone < numbers.txt\necho "$total"', "adding up a file"),
    _b('case "$1" in\n  *.jpg|*.png) echo "picture" ;;\n  *.txt) echo "text" ;;\n  *) echo "other" ;;\nesac', "choosing with case"),
    _b('if grep -q "TODO" notes.txt; then\n  echo "work to do"\nelse\n  echo "all clear"\nfi', "a command as the test"),
    _b('declare -A seen\nwhile read -r pet; do\n  seen[$pet]=1\ndone < animals.txt\necho "${#seen[@]}"', "how many different ones"),
    _b('while IFS=, read -r name team points; do\n  echo "$name plays for $team"\ndone < scores.csv', "splitting a row"),
    _b('for f in photos/*.jpg; do\n  mv "$f" "${f%.jpg}.jpeg"\ndone\nls photos', "renaming many files"),
)
