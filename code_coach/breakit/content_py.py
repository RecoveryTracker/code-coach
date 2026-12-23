"""Break it: the Python rounds. `solve` keeps the promise; `code` does not quite."""

from __future__ import annotations

from code_coach.breakit import Crack, Round


def _r(id, title, level, name, params, types, promise, send, code, solve, *cracks, **more):
    return Round(id=id, title=title, language="python", level=level, name=name, params=params, types=types,
                 promise=promise, send=send, code=code.strip() + "\n", solve=solve, cracks=cracks, **more)


def _biggest_two(numbers):
    different = sorted(set(numbers))
    return different[-2] if len(different) > 1 else None


def _capitals(text):
    return " ".join(w[:1].upper() + w[1:] for w in text.split(" "))


def _median(numbers):
    s = sorted(numbers)
    half = len(s) // 2
    return s[half] if len(s) % 2 else (s[half - 1] + s[half]) / 2


def _mirror(text):
    return text == text[::-1]


def _never_ends(numbers, target):
    """Whether py-search's loop gets stuck: its last step that changes nothing is `low = middle` with middle == low."""
    low, high = 0, len(numbers) - 1
    while low <= high:
        middle = (low + high) // 2
        if numbers[middle] == target:
            return False
        if numbers[middle] > target:
            high = middle - 1
        elif middle == low:
            return True
        else:
            low = middle
    return False


def _strong(password):
    return len(password) >= 8 and any(c.isdigit() for c in password) and any(c.isupper() for c in password)


def _age(age):
    return "" if 0 <= age <= 120 else "An age is from 0 to 120."


def _some(numbers):
    return "" if numbers else "The list needs at least one number."


def _sorted_once(numbers, target):
    return "" if numbers == sorted(set(numbers)) else "The list has to be sorted, smallest first, with no repeats."


ROUNDS = (
    _r("py-average", "The average", 1, "average", ("numbers",), ("ints",),
       "Gives the average of a list of whole numbers. An empty list has an average of 0.",
       "Any list of whole numbers, in square brackets, like [1, 2, 3].",
       """
def average(numbers):
    total = 0
    for number in numbers:
        total += number
    return total / len(numbers)
""", lambda numbers: sum(numbers) / len(numbers) if numbers else 0,
       Crack("empty", "nothing", "No numbers at all",
             "An empty list has length 0, and dividing by 0 is an error. The promise said 0, so the function needs to "
             "check for an empty list before it divides.",
             "What is len(numbers) when there is nothing in the list?", lambda numbers: not numbers, ([],))),

    _r("py-biggest", "The biggest", 1, "biggest", ("numbers",), ("ints",),
       "Gives the biggest number in the list.",
       "A list of one or more whole numbers.",
       """
def biggest(numbers):
    best = 0
    for number in numbers:
        if number > best:
            best = number
    return best
""", max,
       Crack("negative", "negative", "Every number is below zero",
             "best starts at 0, so when every number is negative nothing ever beats it and you get 0, which isn't even "
             "in the list. Starting with best = numbers[0] fixes it.",
             "best starts at 0. Which numbers can never beat 0?", lambda numbers: max(numbers) < 0, ([-1],)),
       allows=_some),

    _r("py-ticket", "Ticket prices", 1, "ticket_price", ("age",), ("int",),
       "Under 5 is free (0). Ages 5 to 17 pay 8. Ages 18 to 64 pay 12. From 65 on, it's 6.",
       "An age from 0 to 120.",
       """
def ticket_price(age):
    if age < 5:
        return 0
    if age < 17:
        return 8
    if age <= 65:
        return 12
    return 6
""", lambda age: 0 if age < 5 else 8 if age <= 17 else 12 if age <= 64 else 6,
       Crack("seventeen", "edge", "The last child ticket",
             "The promise includes 17 in the child price, but age < 17 stops at 16. It should be age <= 17.",
             "Read the second rule in the promise, then the second if. Which age do they disagree about?",
             lambda age: age == 17, (17,)),
       Crack("sixty-five", "edge", "The first senior ticket",
             "The lower price starts at 65, but age <= 65 still charges the full 12. It should be age <= 64.",
             "Try the ages right around where the last price begins.", lambda age: age == 65, (65,)),
       allows=_age),

    _r("py-initials", "Initials", 2, "initials", ("name",), ("text",),
       "Gives the first letter of every word, as capitals: \"ada lovelace\" gives \"AL\". Extra spaces anywhere make no "
       "difference, and empty text gives empty text.",
       "Any text in quotes.",
       """
def initials(name):
    letters = ""
    for word in name.split(" "):
        letters += word[0].upper()
    return letters
""", lambda name: "".join(w[0].upper() for w in name.split()),
       Crack("empty", "nothing", "No name at all",
             "\"\".split(\" \") is not an empty list: it is [\"\"], one empty word. That word has no first letter, so "
             "word[0] fails. Plain split() gives no words at all.",
             "How many words does split(\" \") find in empty text?", lambda name: name == "", ("",)),
       Crack("spaces", "text", "One space too many",
             "split(\" \") cuts at every single space, so two in a row, or one at either end, leave an empty word "
             "between the cuts. split() with nothing in the brackets treats any run of spaces as one gap.",
             "The promise allows extra spaces. Where could you put one?",
             lambda name: name != "" and "" in name.split(" "), (" ",))),

    _r("py-zeros", "Remove the zeros", 2, "remove_zeros", ("numbers",), ("ints",),
       "Gives back the numbers without any zeros, in the same order. The list you pass in is left exactly as it was.",
       "Any list of whole numbers.",
       """
def remove_zeros(numbers):
    for number in numbers:
        if number == 0:
            numbers.remove(number)
    return numbers
""", lambda numbers: [n for n in numbers if n != 0],
       Crack("neighbours", "repeat", "Two zeros side by side",
             "Removing an item shifts the rest left while the loop steps right, so the item after each removed one is "
             "never looked at. Build a new list instead of changing the one you are looping over.",
             "When an item is removed, everything after it moves. What does the loop look at next?",
             lambda numbers: any(a == b == 0 for a, b in zip(numbers, numbers[1:])), ([0, 0],)),
       Crack("changed", "yours", "It changes your list",
             "The answer is right, but the function took the zeros out of your own list to get it. The caller still "
             "has that list and now it's different.",
             "The promise has two sentences. Check the second.", lambda numbers: 0 in numbers, ([0],)),
       keeps=True),

    _r("py-second", "Second place", 2, "second_biggest", ("numbers",), ("ints",),
       "Gives the second biggest value in the list. The same value twice counts once, so [5, 5, 3] gives 3. When there "
       "is no second value it gives None.",
       "Any list of whole numbers.",
       """
def second_biggest(numbers):
    ordered = sorted(numbers)
    return ordered[-2]
""", _biggest_two,
       Crack("short", "one", "Not enough numbers",
             "With fewer than two numbers there is no ordered[-2], so it raises IndexError. The promise said None.",
             "How many numbers does ordered[-2] need?", lambda numbers: len(numbers) < 2, ([],)),
       Crack("tie", "repeat", "A tie for first",
             "Sorting keeps repeats, so when the biggest value is there twice, ordered[-2] is that same value again. "
             "sorted(set(numbers)) drops the repeats first.",
             "What if two numbers share first place?",
             lambda numbers: len(numbers) > 1 and numbers.count(max(numbers)) > 1, ([0, 0],))),

    _r("py-mirror", "Same both ways", 2, "is_mirror", ("text",), ("text",),
       "Says whether the text reads the same forwards and backwards. Spaces and capital letters are ignored, so "
       "\"Never odd or even\" gives True.",
       "Any text in quotes.",
       """
def is_mirror(text):
    backwards = text[::-1]
    return text == backwards
""", lambda text: _mirror(text.replace(" ", "").lower()),
       Crack("capitals", "text", "A capital on one side",
             "\"A\" and \"a\" are different characters, so \"Aa\" does not match its reverse. The text has to go through "
             ".lower() first.",
             "The promise ignores two things. The code ignores neither. Start with capitals.",
             lambda text: not _mirror(text.replace(" ", "")), ("Aa",)),
       Crack("spaces", "text", "A space on one side",
             "The space is compared like any other character. Taking the spaces out first, with "
             ".replace(\" \", \"\"), keeps the promise.",
             "Put a space somewhere that doesn't mirror.", lambda text: not _mirror(text.lower()), (" a",))),

    _r("py-chunks", "Cut into pieces", 2, "chunks", ("items", "length"), ("ints", "int"),
       "Cuts a list into pieces of the given length, in order. The last piece is shorter when the items run out: "
       "chunks([1, 2, 3], 2) gives [[1, 2], [3]].",
       "A list of whole numbers, then a length of 1 or more.",
       """
def chunks(items, length):
    pieces = []
    for start in range(0, len(items) - length + 1, length):
        pieces.append(items[start:start + length])
    return pieces
""", lambda items, length: [items[i:i + length] for i in range(0, len(items), length)],
       Crack("leftover", "uneven", "The leftovers vanish",
             "range stops at the last place a full piece fits, so the items after it are dropped without a word. "
             "range(0, len(items), length) starts a piece wherever items are left; slicing past the end is safe.",
             "Pick a length that doesn't fit evenly.", lambda items, length: len(items) % length != 0, ([0], 2)),
       allows=lambda items, length: "" if length >= 1 else "The length has to be 1 or more."),

    _r("py-leap", "Leap years", 2, "is_leap", ("year",), ("int",),
       "A year is a leap year when it divides by 4. Years that divide by 100 are not, unless they also divide by 400.",
       "A year, 1 or later.",
       """
def is_leap(year):
    if year % 100 == 0:
        return False
    return year % 4 == 0
""", lambda year: year % 400 == 0 or (year % 4 == 0 and year % 100 != 0),
       Crack("four-hundred", "edge", "The exception to the exception",
             "The code has the 4 rule and the 100 rule but forgot the 400 one, so it says 2000 was not a leap year. It "
             "was. The rarest rule is the one that gets forgotten, and the one worth testing.",
             "Count the rules in the promise. Count them in the code.", lambda year: year % 400 == 0, (400,)),
       allows=lambda year: "" if year >= 1 else "The year has to be 1 or later."),

    _r("py-median", "The middle value", 3, "median", ("numbers",), ("ints",),
       "Gives the middle value once the numbers are put in order. With an even count there are two middle values, and "
       "it gives the average of them.",
       "A list of one or more whole numbers.",
       """
def median(numbers):
    middle = len(numbers) // 2
    return numbers[middle]
""", _median,
       Crack("even", "uneven", "No single middle",
             "With an even count the middle falls between two values, and this just takes the right-hand one. It has to "
             "average the pair.",
             "Where is the middle of two numbers?", lambda numbers: len(numbers) % 2 == 0, ([0, 1],)),
       Crack("unsorted", "order", "Nobody sorted them",
             "The middle position is only the middle value when the list is in order. The function never sorts, and "
             "never says it needs you to.",
             "Use an odd count, and think about the word \"order\" in the promise.",
             lambda numbers: len(numbers) % 2 == 1, ([0, 1, 0],)),
       allows=_some),

    _r("py-capitals", "Capital letters", 3, "capitals", ("text",), ("text",),
       "Turns the first character of every word into a capital and leaves the rest of the word exactly as it was. "
       "Words are separated by spaces.",
       "Any text in quotes.",
       """
def capitals(text):
    return text.title()
""", _capitals,
       Crack("inside", "text", "A mark inside a word",
             "title() starts a new word after anything that isn't a letter, so \"it's\" becomes \"It'S\". Real "
             "programs ship this bug all the time.",
             "title() decides for itself where words begin. Try a word like it's.",
             lambda text: any(b.islower() and not a.isalpha() and a != " " for a, b in zip(text, text[1:])), ("'a",)),
       Crack("shouting", "text", "Capitals that were already there",
             "title() also makes every other letter small, so \"NASA\" becomes \"Nasa\". The promise was to leave the "
             "rest alone.",
             "What does title() do to letters that are already capitals?",
             lambda text: any(b.isupper() and a.isalpha() for a, b in zip(text, text[1:])), ("AA",))),

    _r("py-search", "Find it fast", 3, "find", ("numbers", "target"), ("ints", "int"),
       "Gives the position of target in a sorted list, or -1 when it isn't there. It always finishes.",
       "A sorted list of whole numbers with no repeats, then the number to look for.",
       """
def find(numbers, target):
    low = 0
    high = len(numbers) - 1
    while low <= high:
        middle = (low + high) // 2
        if numbers[middle] == target:
            return middle
        if numbers[middle] < target:
            low = middle
        else:
            high = middle - 1
    return -1
""", lambda numbers, target: numbers.index(target) if target in numbers else -1,
       Crack("forever", "forever", "It never stops",
             "When low and middle are the same place, low = middle changes nothing and the loop goes round for ever. "
             "The middle has already been checked, so it should be low = middle + 1.",
             "Look for a line in the loop that can leave everything as it was.", _never_ends, ([0], 1), hangs=True),
       allows=_sorted_once),

    _r("py-password", "Strong passwords", 3, "is_strong", ("password",), ("text",),
       "Says whether a password is strong: 8 or more characters, with at least one digit and at least one capital "
       "letter.",
       "Any text in quotes.",
       """
def is_strong(password):
    if len(password) <= 8:
        return False
    has_digit = any(c in "123456789" for c in password)
    has_capital = any(c.isupper() for c in password)
    return has_digit and has_capital
""", _strong,
       Crack("eight", "edge", "Exactly 8 characters",
             "\"8 or more\" includes 8, but <= 8 turns it away. It should be len(password) < 8.",
             "You can't see the code, so test the numbers in the promise. What happens right at the limit?",
             lambda password: len(password) == 8, ("A1aaaaaa",)),
       Crack("zero", "zero", "The digit it forgot",
             "The list of digits starts at 1, so a password whose only digit is 0 is turned away. c.isdigit() knows "
             "all ten.",
             "Not every digit is treated the same. Use a long password and change only the digit.",
             lambda password: not any(c in "123456789" for c in password), ("A0aaaaaa",)),
       sealed=True),
)
