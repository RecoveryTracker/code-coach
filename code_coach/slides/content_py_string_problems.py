"""String Problems: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 133

DECK = Deck(
    id="py-string-problems",
    title="String Problems",
    language="python",
    blurb="Anagrams, palindromes, compression, atoi, pattern matching and other string questions interviews ask.",
    slides=(
        Slide(
            title="Valid anagram",
            text="Two words are anagrams if they use the same letters the same number of times. Compare Counters, or compare the sorted letters.",
            code=r"""from collections import Counter
print(Counter("listen") == Counter("silent"))
print(Counter("rat") == Counter("car"))
print(sorted("rat") == sorted("tar"))""",
            output="True\nFalse\nTrue",
            point="Same letter counts means anagram.",
        ),
        Slide(
            title="First unique character",
            text="Count every letter once, then scan again from the left for the first letter whose count is 1. Return -1 if there is none.",
            code=r"""from collections import Counter
def first_unique(s):
    c = Counter(s)
    return next((i for i, ch in enumerate(s) if c[ch] == 1), -1)
print(first_unique("loveleetcode"), first_unique("aabb"))""",
            output="2 -1",
            point="Two passes: count, then look.",
        ),
        Slide(
            title="Longest common prefix",
            text="Start with the first word as the prefix. For each other word, chop the prefix one letter at a time until the word starts with it.",
            code=r"""words = ["flower", "flow", "flight"]
prefix = words[0]
for w in words[1:]:
    while not w.startswith(prefix):
        prefix = prefix[:-1]
print(repr(prefix))""",
            output="'fl'",
            point="Shrink the prefix until every word agrees.",
        ),
        Slide(
            title="Reverse the words",
            text="To reverse the order of words in place, first reverse the whole string, then reverse each word back. Both reversals are simple two-pointer swaps in lower-level languages.",
            code=r"""s = "the sky is blue"
rev = s[::-1]
print(rev)
print(" ".join(w[::-1] for w in rev.split()))""",
            output="eulb si yks eht\nblue is sky the",
            point="Reverse everything, then reverse each word.",
        ),
        Slide(
            title="Is it a subsequence?",
            text="Letters of s must appear in t in order, with gaps allowed. Using one shared iterator over t, each 'ch in it' keeps reading forward from where the last match stopped.",
            code=r"""def is_subseq(s, t):
    it = iter(t)
    return all(ch in it for ch in s)
print(is_subseq("ace", "abcde"), is_subseq("aec", "abcde"))""",
            output="True False",
            point="'x in iterator' consumes up to the match.",
        ),
        Slide(
            title="Isomorphic strings",
            text="Two strings have the same shape if each letter always maps to the same partner, both ways. That holds when the count of distinct letters, distinct partners and distinct pairs are all equal.",
            code=r"""def iso(a, b):
    return len(set(a)) == len(set(b)) == len(set(zip(a, b)))
print(iso("egg", "add"), iso("foo", "bar"), iso("badc", "baba"))""",
            output="True False False",
            point="One-to-one mapping: the three set sizes must match.",
        ),
        Slide(
            title="String compression",
            text="Replace each run of the same letter with the letter and its length. Walk i to the start of a run, push j to the end, and write both.",
            code=r"""s = "aabcccccaaa"
out, i = [], 0
while i < len(s):
    j = i
    while j < len(s) and s[j] == s[i]: j += 1
    out.append(s[i] + str(j - i)); i = j
print("".join(out))""",
            output="a2b1c5a3",
            point="A run starts at i and ends where the letter changes.",
        ),
        Slide(
            title="Longest palindromic substring",
            text="Every palindrome has a centre. Grow outward from each letter (odd length) and from each gap between letters (even length) while both ends match, and keep the longest.",
            code=r"""def longest(s):
    best = ""
    for c in range(len(s)):
        for lo, hi in ((c, c), (c, c + 1)):
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]: lo -= 1; hi += 1
            best = max(best, s[lo + 1:hi], key=len)
    return best
print(longest("babad"), longest("cbbd"))""",
            output="bab bb",
            point="Expand around 2n - 1 centres: O(n^2).",
        ),
        Slide(
            title="Count palindromic substrings",
            text="Use the same expansion, but count every successful step instead of keeping the longest. There are 2n - 1 centres, numbered so that c // 2 and the parity of c give the two starting positions.",
            code=r"""def count(s):
    total = 0
    for c in range(2 * len(s) - 1):
        lo, hi = c // 2, c // 2 + c % 2
        while lo >= 0 and hi < len(s) and s[lo] == s[hi]: total += 1; lo -= 1; hi += 1
    return total
print(count("abc"), count("aaa"))""",
            output="3 6",
            point="Each successful expansion is one more palindrome.",
        ),
        Slide(
            title="Zigzag conversion",
            text="Write the letters down and up a set of rows, like a zigzag, then read row by row. Keep a row number and a step that flips direction at the top and bottom row.",
            code=r"""s, n = "PAYPALISHIRING", 3
rows, r, step = [""] * n, 0, 1
for ch in s:
    rows[r] += ch
    if r == 0: step = 1
    elif r == n - 1: step = -1
    r += step
print("".join(rows))""",
            output="PAHNAPLSIIGYIR",
            point="Bounce the row index between 0 and n - 1.",
        ),
        Slide(
            title="String to integer (atoi)",
            text="Strip spaces, read one optional sign, read digits until the first non-digit, and clamp the result to the 32-bit range. No digits at all means 0.",
            code=r"""def atoi(s):
    s = s.strip()
    sign = -1 if s[:1] == "-" else 1
    if s[:1] in ("+", "-"): s = s[1:]
    n = 0
    for ch in s:
        if not ch.isdigit(): break
        n = n * 10 + int(ch)
    return max(-2**31, min(2**31 - 1, sign * n))
print(atoi("  -42abc"), atoi("words 7"), atoi("99999999999"))""",
            output="-42 0 2147483647",
            point="Order: spaces, sign, digits, clamp.",
        ),
        Slide(
            title="Same shape: match a pattern",
            text="Give each letter the position of its first appearance. Words with the same list of positions follow the same pattern, so 'abb', 'xyy' and 'mee' match each other.",
            code=r"""def shape(w): return [w.index(c) for c in w]
words = ["abb", "xyy", "abc", "mee"]
print(shape("abb"))
print([w for w in words if shape(w) == shape("abb")])""",
            output="[0, 1, 1]\n['abb', 'xyy', 'mee']",
            point="Normalise to first-seen positions, then compare.",
        ),
        Slide(
            title="Rolling hash: slide a fingerprint",
            text="Searching a text for a pattern by comparing every window is slow. KMP skips re-reading; a rolling hash updates a window's number in O(1) by dropping the left digit and adding the right one.",
            code=r"""text = "31415"; k = 3; mod = 97
h = int(text[:k]) % mod
hs = [h]
for i in range(k, len(text)):
    h = ((h - int(text[i - k]) * 10 ** (k - 1)) * 10 + int(text[i])) % mod
    hs.append(h)
print(hs, [int(text[i:i + k]) % mod for i in range(3)])""",
            output="[23, 44, 27] [23, 44, 27]",
            point="Drop the old digit, add the new: O(1) per step.",
        ),
        Slide(
            title="Fewest deletions to a palindrome",
            text="Keep the longest palindromic subsequence and delete everything else. That subsequence is the longest common subsequence of the string and its reverse.",
            code=r"""def lcs(a, b):
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            dp[i + 1][j + 1] = dp[i][j] + 1 if x == y else max(dp[i][j + 1], dp[i + 1][j])
    return dp[-1][-1]
for s in ("agbcba", "abcd"): print(len(s) - lcs(s, s[::-1]))""",
            output="1\n3",
            point="Deletions = length - LCS(s, reversed s).",
        ),
        Slide(
            title="Is one string a rotation of another?",
            text="Every rotation of a string appears inside the string written twice. So check the lengths match, then check whether b is inside a + a.",
            code=r"""for a, b in (("waterbottle", "erbottlewat"), ("abcd", "acbd")):
    print(len(a) == len(b) and b in a + a)""",
            output="True\nFalse",
            point="Rotations of a all live inside a + a.",
        ),
    ),
)
