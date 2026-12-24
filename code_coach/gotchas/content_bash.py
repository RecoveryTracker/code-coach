"""Gotchas, Bash: run by bash 5 inside the box (code_coach/bashbox); portability notes are in langs.py (`bash`)."""

from __future__ import annotations

from .items import Item, make

q = make("bash")

ITEMS: tuple[Item, ...] = (
    # ── Quotes, spaces and = ───────────────────────────────────────────────
    q("single-quotes", r'''
        name="Ana"
        echo 'Hi $name'
    ''', "Hi $name", ["Hi Ana", "Hi", "Hi name"],
      "Single quotes switch off the dollar sign",
      """Inside single quotes every character is just itself, so the text $name is printed as it stands. Double
      quotes keep the text in one piece and still fill in variables."""),
    q("unquoted-words", r'''
        file="my notes"
        for f in $file; do
          echo -n "[$f]"
        done
        echo
    ''', "[my][notes]", ["[my notes]", "[mynotes]", "[my]"],
      "An unquoted variable is split at its spaces",
      """Without quotes Bash cuts the value into words, so the loop runs twice. This is why scripts break on file
      names with spaces. Write "$file" to keep it whole."""),
    q("spaces-around-equals", r'''
        x="old"
        x = "new" 2>/dev/null
        echo "$x"
    ''', "old", ["new", "= new", "x"],
      "x = 5 is not an assignment: it runs a program called x",
      """With spaces, x is a command and = and new are its arguments. No such command exists, the error is thrown
      away here, and the variable keeps its old value. An assignment has no spaces around the =."""),
    q("unquoted-squeeze", r'''
        s="a   b"
        echo "${#s} $(echo $s | wc -c)"
    ''', "5 4", ["5 6", "5 5", "3 4"],
      "Unquoted, a run of spaces shrinks to one",
      """The variable holds 5 characters. Unquoted, echo is handed two words, a and b, and joins them with one space:
      3 characters plus the end of the line makes 4."""),
    q("plus-equals-text", r'''
        a=5
        a+=1
        echo "$a"
    ''', "51", ["6", "5", "5+1"],
      "Variables are text, so += glues",
      """Bash does no arithmetic unless you ask for it. += puts the character 1 on the end of the text 5. Write
      (( a += 1 )) to add."""),
    q("plus-equals-integer", r'''
        declare -i a=5
        a+=1
        echo "$a"
    ''', "6", ["51", "5", "5+1"],
      "declare -i makes += add",
      """A variable declared as an integer has everything assigned to it worked out as arithmetic, so here += really
      adds. Without declare -i the same line gives 51."""),

    # ── Numbers ────────────────────────────────────────────────────────────
    q("integer-division", r'''
        echo $(( 7 / 2 * 2 ))
    ''', "6", ["7", "7.0", "8"],
      "Division drops the remainder straight away",
      """Bash only has whole numbers. 7 / 2 is 3, and 3 * 2 is 6: the half was lost before the multiplication
      happened."""),
    q("leading-zero", r'''
        n=010
        echo $(( n + 1 ))
    ''', "9", ["11", "011", "10"],
      "A number starting with 0 is read in base 8",
      """010 in base 8 is 8, and adding 1 gives 9. It bites with dates and times, where 08 and 09 are not even
      valid. Write 10#$n to say base 10."""),
    q("compare-as-text", r'''
        [[ 10 < 9 ]] && echo "yes" || echo "no"
    ''', "yes", ["no", "1", "0"],
      "< inside [[ ]] compares text, not numbers",
      """As text, 10 comes before 9 because the character 1 comes before 9. For numbers use -lt, or (( 10 < 9 ))."""),
    q("redirect-in-test", r'''
        [ 2 > 10 ] && echo "yes" || echo "no"
    ''', "yes", ["no", "0", "1"],
      "In [ ] a > is a redirect, and makes a file",
      """[ is an ordinary command, so > 10 sends its output to a file called 10. What is left is [ 2 ], which only
      asks whether the text 2 is non-empty: yes. Use -gt, or (( 2 > 10 ))."""),
    q("eq-with-words", r'''
        [[ "apple" -eq 0 ]] && echo "yes" || echo "no"
    ''', "yes", ["no", "apple", "0"],
      "-eq turns a word into a variable's value: 0 if there is none",
      """-eq works out both sides as arithmetic. There, apple is the name of a variable, and one that was never set
      counts as 0. Use == to compare text."""),
    q("formula-in-variable", r'''
        x="2+3"
        echo $(( x * 2 ))
    ''', "10", ["8", "2+32", "4"],
      "A name inside $(( )) is worked out first, as a whole",
      """Without a dollar sign, x is evaluated by itself: 2+3 is 5, and 5 * 2 is 10. With $x the text would be
      pasted in instead, giving 2+3*2, which is 8."""),
    q("formula-pasted-in", r'''
        x="2+3"
        echo $(( $x * 2 ))
    ''', "8", ["10", "2+32", "4"],
      "$x pastes text into the sum before any arithmetic",
      """The line becomes 2+3*2, and multiplication goes first, so it is 8. Written as x, without the dollar sign,
      it would be worked out as a unit and give 10."""),
    q("increment-from-zero", r'''
        i=0
        (( i++ )) && echo "yes" || echo "no"
    ''', "no", ["yes", "0", "1"],
      "(( )) counts as a failure when its result is 0",
      """i++ gives the value before adding, which is 0, and (( )) reports 0 as false. i is now 1 all the same. Under
      set -e this innocent line ends a script."""),
    q("exit-wraps", r'''
        ( exit 256 )
        echo "$?"
    ''', "0", ["256", "1", "255"],
      "An exit status only goes from 0 to 255",
      """The number is kept in one byte, so 256 wraps round to 0: a failure that reports success. Exit with something
      between 1 and 125."""),

    # ── Tests ──────────────────────────────────────────────────────────────
    q("bracket-false", r'''
        [ false ] && echo "yes" || echo "no"
    ''', "yes", ["no", "false", "1"],
      "[ word ] is true for any word at all",
      """With one word inside, [ ] asks only whether the text is non-empty, and the word false has five letters. To
      run the command false, leave the brackets off."""),
    q("n-with-nothing", r'''
        x=""
        [ -n $x ] && echo "full" || echo "empty"
    ''', "full", ["empty", "-n", "x"],
      "An empty unquoted variable vanishes from the line",
      """Bash removes $x altogether, leaving [ -n ], which is the one-word test: is the text -n non-empty? Yes. Quote
      it, [ -n "$x" ], or use [[ ]], which does not split."""),
    q("quoted-pattern", r'''
        f="notes.txt"
        [[ $f == "*.txt" ]] && echo "yes" || echo "no"
    ''', "no", ["yes", "notes.txt", "*.txt"],
      "Quotes turn a pattern into plain text",
      """In quotes the star is only a star, so the name would have to be exactly *.txt. Leave the right side
      unquoted to match: [[ $f == *.txt ]]."""),
    q("and-or-is-not-if", r'''
        true && false || echo "ran"
    ''', "ran", ["nothing", "true", "false"],
      "a && b || c also runs c when b fails",
      """It is not if and else. true succeeds, so false runs; false fails, so the part after || runs too. Use a real if
      when the middle command can fail."""),
    q("case-first-match", r'''
        case "cat" in
          c*) echo "starts with c" ;;
          cat) echo "a cat" ;;
          *) echo "other" ;;
        esac
    ''', "starts with c", ["a cat", "other", "starts with c a cat"],
      "case takes the first pattern that fits, not the best one",
      """The patterns are tried from the top, and c* already fits cat. Put the most particular pattern first."""),

    # ── Patterns and braces ────────────────────────────────────────────────
    q("glob-no-match", r'''
        for f in *.xyz; do
          echo "$f"
        done
    ''', "*.xyz", ["nothing", ".xyz", "xyz"],
      "A pattern that matches nothing stays as it is",
      """No file ends in .xyz, so Bash passes the pattern along untouched and the loop runs once with it. Check
      [[ -e $f ]] inside the loop, or turn on nullglob."""),
    q("brace-with-variable", r'''
        n=3
        echo {1..$n}
    ''', "{1..3}", ["1 2 3", "1 3", "{1..$n}"],
      "Braces are expanded before variables",
      """When Bash looks at the braces, $n is still the text $n, which is not a number, so it leaves them alone and
      fills in the variable afterwards. Use seq "$n" or for (( ))."""),
    q("trim-one-or-all", r'''
        f="site.tar.gz"
        echo "${f%.*} ${f%%.*}"
    ''', "site.tar site", ["site site.tar", "site.tar site.tar", "gz tar.gz"],
      "% cuts the shortest match from the end, %% the longest",
      """.* fits both .gz and .tar.gz. One % removes the shorter, two remove the longer. # and ## do the same from the
      front."""),
    q("negative-slice", r'''
        s="abcdef"
        echo "${s:-2} ${s: -2}"
    ''', "abcdef ef", ["ef ef", "ef abcdef", "cdef ef"],
      ":- is the fallback, so a negative slice needs a space",
      """${s:-2} means: s, or 2 if s is empty. With a space before the minus it is a slice that starts two characters
      from the end."""),
    q("dash-or-colon-dash", r'''
        x=""
        echo "[${x-a}] [${x:-a}]"
    ''', "[] [a]", ["[a] [a]", "[a] []", "[] []"],
      "The colon makes an empty value count as missing",
      """${x-a} falls back only when x was never set, and here it is set, to nothing. ${x:-a} falls back for an empty
      value as well."""),
    q("assign-default", r'''
        echo "${y:=7} $y"
    ''', "7 7", ["7", "=7", "7 0"],
      ":= also saves the fallback in the variable",
      """:- only borrows the fallback for that one spot. := gives it to the variable too, so the second $y prints 7."""),

    # ── Pipes, subshells and statuses ──────────────────────────────────────
    q("loop-after-pipe", r'''
        n=0
        printf "a\nb\nc\n" | while read -r x; do
          (( n++ ))
        done
        echo "$n"
    ''', "0", ["3", "1", "2"],
      "A loop on the end of a pipe runs in a copy of the shell",
      """Each part of a pipe is its own process. The loop counts to 3 in its copy of n, and the copy is thrown away.
      Feed the loop with done < file or done < <(command) instead."""),
    q("parentheses-copy", r'''
        x=1
        ( x=2 )
        { x=$(( x + 5 )); }
        echo "$x"
    ''', "6", ["7", "1", "2"],
      "( ) works on a copy of your variables, { } on the real ones",
      """The change inside ( ) is lost when its subshell ends, so x is still 1. The braces run in the current shell, and
      1 + 5 is 6."""),
    q("not-exported", r'''
        x=1
        bash -c 'echo "[$x]"'
    ''', "[]", ["[1]", "[$x]", "1"],
      "Other programs only see exported variables",
      """A plain variable belongs to this shell. The new bash is another program and starts without it. Write export x=1
      to pass it on."""),
    q("prefix-assignment", r'''
        x=1
        x=2 echo "$x"
    ''', "1", ["2", "1 2", "x=2 1"],
      "$x is filled in before the x=2 in front takes effect",
      """The shell first replaces $x with 1, then runs echo with x set to 2 in its environment only. echo never looks at
      it."""),
    q("status-is-overwritten", r'''
        false
        echo "failed?" > /dev/null
        echo "$?"
    ''', "0", ["1", "failed?", "false"],
      "$? only remembers the very last command",
      """The echo in between succeeded, so $? is 0 and the failure is forgotten. Save it at once: status=$?."""),
    q("local-hides-failure", r'''
        f() {
          local x=$(false)
          echo "$?"
        }
        f
    ''', "0", ["1", "false", "x"],
      "local is a command too, and it succeeded",
      """$? holds the status of local, not of the command inside $( ). Declare first and assign on the next line: local x,
      then x=$(false)."""),
    q("pipe-status", r'''
        false | true
        echo "$?"
    ''', "0", ["1", "1 0", "false"],
      "A pipe reports only its last command",
      """true came last and succeeded, so the failure before it goes unnoticed. set -o pipefail makes the pipe fail when
      any part does."""),
    q("set-e-in-and", r'''
        set -e
        f() {
          false
          echo -n "a"
        }
        f && echo "b"
    ''', "ab", ["a", "b", "nothing"],
      "set -e is switched off inside a command that is being tested",
      """Because f stands in front of &&, Bash ignores set -e for everything inside it, so the script carries straight on
      past false."""),
    q("redirect-order", r'''
        { echo "out"; echo "err" >&2; } 2>&1 >/dev/null
    ''', "err", ["out", "out err", "nothing"],
      "Redirects are read from left to right",
      """2>&1 points errors at where output goes right now, the screen. Only then is output sent to /dev/null. To silence
      both, write >/dev/null 2>&1."""),
    q("sort-into-itself", r'''
        printf "b\na\n" > list.txt
        sort list.txt > list.txt
        wc -c < list.txt
    ''', "0", ["4", "2", "8"],
      "> empties the file before the command starts",
      """The shell opens and clears list.txt first, so sort reads an empty file and the data is gone. Use sort -o list.txt
      list.txt, or write to another file."""),
    q("trailing-newlines", r'''
        x=$(printf 'hi\n\n\n')
        echo "${#x}"
    ''', "2", ["5", "3", "8"],
      "$( ) drops every newline from the end",
      """The command prints 5 characters, but command substitution removes all the newlines at the end, leaving hi."""),

    # ── Arrays and arguments ───────────────────────────────────────────────
    q("array-without-index", r'''
        a=(x y z)
        echo "$a"
    ''', "x", ["x y z", "(x y z)", "3"],
      "$a on an array is only its first element",
      """A bare $a means ${a[0]}. For all of them write "${a[@]}"."""),
    q("array-length", r'''
        a=(apple fig)
        echo "${#a} ${#a[@]}"
    ''', "5 2", ["2 2", "2 5", "8 2"],
      "${#a} is the length of the first element",
      """${#a} counts the letters in ${a[0]}, apple. ${#a[@]} counts the elements."""),
    q("unset-leaves-a-hole", r'''
        a=(x y z)
        unset 'a[1]'
        echo "${#a[@]} ${a[2]}"
    ''', "2 z", ["2 y", "3 z", "2"],
      "Removing an element does not move the others",
      """Two elements remain, still at positions 0 and 2. Counting from 0 up to the length would now miss z. Loop over
      "${a[@]}" instead."""),
    q("missing-declare", r'''
        a[red]=1
        a[blue]=2
        echo "${a[red]}"
    ''', "2", ["1", "1 2", "red"],
      "Without declare -A, names are all position 0",
      """An ordinary array works out its index as arithmetic. red and blue are unset variables, so both are 0, and the
      second line overwrote the first. Start with declare -A a."""),
    q("star-and-at", r'''
        count() { echo -n "$# "; }
        set -- "a b" c
        count $@; count "$@"; count "$*"; echo "."
    ''', "3 2 1 .", ["2 2 2 .", "2 2 1 .", "3 3 1 ."],
      'Only "$@" in quotes keeps the arguments as they were',
      """Unquoted, "a b" is split and makes three. "$@" gives back the two originals. "$*" joins everything into one
      piece."""),
    q("read-leftovers", r'''
        IFS=, read -r a b <<< "1,2,3"
        echo "$b"
    ''', "2,3", ["2", "3", "1,2,3"],
      "The last name in read takes everything that is left",
      """There are three pieces and two names, so b gets the whole remainder, comma included. Add a third name to catch
      the rest."""),

    # ── The usual tools ────────────────────────────────────────────────────
    q("printf-repeats", r'''
        printf "%s-" a b c
        echo
    ''', "a-b-c-", ["a-", "a b c-", "a-b-c"],
      "printf reuses its format until the arguments run out",
      """One %s and three arguments: the format is applied three times, dash included."""),
    q("uniq-needs-sort", r'''
        printf "a\nb\na\n" | uniq | wc -l
    ''', "3", ["2", "1", "0"],
      "uniq only drops repeats that are next to each other",
      """The two a lines have a b between them, so both stay. Sort first, or use sort -u."""),
    q("sort-is-text", r'''
        printf "9\n10\n100\n" | sort | tail -n 1
    ''', "9", ["100", "10", "0"],
      "sort compares text unless you say -n",
      """Character by character, 9 comes after anything starting with 1, so it is last. sort -n puts 100 last."""),
    q("dot-in-grep", r'''
        printf "a.b\naxb\n" | grep -c "a.b"
    ''', "2", ["1", "0", "3"],
      "In a grep pattern a dot means any character",
      """a.b fits axb as well. Use grep -F for plain text, or write the dot as \\. in the pattern."""),
    q("tr-is-letters", r'''
        echo "hello" | tr "he" "x"
    ''', "xxllo", ["xllo", "xello", "hello"],
      "tr swaps single characters, never words",
      """It maps h to x and e to x, stretching the shorter list to fit. To replace the word he, use sed."""),
    q("last-line-lost", r'''
        printf "a\nb" | while read -r line; do
          echo -n "$line "
        done
        echo "end"
    ''', "a end", ["a b end", "end", "b end"],
      "read reports failure on a last line with no newline",
      """read does put b in line, but it also reports the end of the input, so the loop stops before using it. Write while
      read -r line || [[ -n $line ]]."""),
    q("wc-counts-newlines", r'''
        printf "a\nb" | wc -l
    ''', "1", ["2", "0", "3"],
      "wc -l counts line endings, not lines",
      """The second line has no newline after it, so only one is counted. Files saved without a final newline look one line
      short."""),
)
