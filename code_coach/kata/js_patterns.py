"""Forms in JavaScript: the same interview patterns as the Python set.

Every kata here is the JavaScript twin of one in py_patterns.py: the same
inputs, the same pinned-down answer, the same hand-written checks (a list is
an array, True is true, an empty list is an empty array - the answers mean the
same in both languages). The oracle is therefore the Python reference, and the
worked answer is JavaScript, run through the real driver against it.
"""

from __future__ import annotations

from code_coach.kata import Kata
from code_coach.kata.py_patterns import PATTERNS

FAMILY = "Patterns: JavaScript"
_BY_ID = {k.id: k for k in PATTERNS}


def _twin(py_id: str, name: str, brief: str, example: str, answer: str,
          hint: str = "") -> Kata:
    p = _BY_ID[py_id]
    return Kata(
        id="js-" + py_id, level=p.level, language="javascript", name=name,
        brief=brief, params=p.params, family=FAMILY, example=example,
        hint=hint or p.hint, cases=p.cases, solve=p.solve, checks=p.checks,
        js_answer=answer.strip(),
    )


JS_PATTERNS: tuple[Kata, ...] = (
    _twin(
        "pat-max-window-sum", "maxWindowSum",
        "Return the largest sum of k numbers that sit next to each other in "
        "the array. If k is below 1 or larger than the array, return 0.",
        "maxWindowSum([1, 2, 3, 4], 2) is 7",
        """
function maxWindowSum(nums, k) {
  if (k < 1 || k > nums.length) return 0;
  let window = 0;
  for (let i = 0; i < k; i++) window += nums[i];
  let best = window;
  for (let i = k; i < nums.length; i++) {
    window += nums[i] - nums[i - k];
    best = Math.max(best, window);
  }
  return best;
}
""",
    ),
    _twin(
        "pat-climb-ways", "climbWays",
        "A staircase has n steps and you climb 1 or 2 at a time. Return how "
        "many different sequences of climbs reach exactly the top. Zero "
        "steps has one way: do nothing.",
        "climbWays(3) is 3  (1+1+1, 1+2, 2+1)",
        """
function climbWays(n) {
  let before = 1;
  let now = 1;
  for (let i = 1; i < n; i++) [before, now] = [now, before + now];
  return now;
}
""",
    ),
    _twin(
        "pat-two-sum-indices", "twoSumIndices",
        "Find two different positions whose numbers add up to target and "
        "return them as [first, second] with first < second. If several "
        "pairs work, take the one whose second position is smallest, and "
        "then the one whose first position is smallest. If no pair works, "
        "return an empty array.",
        "twoSumIndices([2, 7, 11, 15], 9) is [0, 1]",
        """
function twoSumIndices(nums, target) {
  const seen = new Map();
  for (let j = 0; j < nums.length; j++) {
    const need = target - nums[j];
    if (seen.has(need)) return [seen.get(need), j];
    if (!seen.has(nums[j])) seen.set(nums[j], j);
  }
  return [];
}
""",
        "For each number you only need to know whether target minus it was "
        "seen earlier, and where. A Map answers that at once.",
    ),
    _twin(
        "pat-has-pair-with-sum", "hasPairWithSum",
        "The array is sorted from smallest to largest. Return true if two "
        "numbers at different positions add up to target, otherwise false. "
        "A number cannot be paired with itself.",
        "hasPairWithSum([1, 2, 3, 4], 6) is true",
        """
function hasPairWithSum(nums, target) {
  let left = 0;
  let right = nums.length - 1;
  while (left < right) {
    const total = nums[left] + nums[right];
    if (total === target) return true;
    if (total < target) left++;
    else right--;
  }
  return false;
}
""",
    ),
    _twin(
        "pat-search-insert", "searchInsert",
        "The array is sorted from smallest to largest with no repeats. "
        "Return the position of target, or, if it is not there, the "
        "position where it would have to be inserted to keep it sorted.",
        "searchInsert([1, 3, 5, 6], 2) is 1",
        """
function searchInsert(nums, target) {
  let lo = 0;
  let hi = nums.length;
  while (lo < hi) {
    const mid = Math.floor((lo + hi) / 2);
    if (nums[mid] < target) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}
""",
    ),
    _twin(
        "pat-valid-brackets", "validBrackets",
        "The text holds only the characters ( ) [ ] { }. Return true if "
        "every bracket is closed by the same kind, in the right order, and "
        "none is left open. The empty text is valid.",
        "validBrackets(\"([]){}\") is true, validBrackets(\"([)]\") is false",
        """
function validBrackets(text) {
  const pairs = { ")": "(", "]": "[", "}": "{" };
  const stack = [];
  for (const ch of text) {
    if (ch === "(" || ch === "[" || ch === "{") stack.push(ch);
    else if (stack.pop() !== pairs[ch]) return false;
  }
  return stack.length === 0;
}
""",
    ),
    _twin(
        "pat-range-sums", "rangeSums",
        "queries is an array of [i, j] pairs. For each one, return the sum "
        "of nums from position i to position j, both included. Return the "
        "answers in the order the queries came. The arrays you were given "
        "must not change.",
        "rangeSums([1, 2, 3, 4], [[0, 3], [1, 2]]) is [10, 5]",
        """
function rangeSums(nums, queries) {
  const prefix = [0];
  for (const n of nums) prefix.push(prefix[prefix.length - 1] + n);
  return queries.map(([i, j]) => prefix[j + 1] - prefix[i]);
}
""",
    ),
    _twin(
        "pat-longest-unique-run", "longestUniqueRun",
        "Return the length of the longest stretch of characters in the "
        "text, next to each other, in which no character appears twice.",
        "longestUniqueRun(\"abcabcbb\") is 3",
        """
function longestUniqueRun(text) {
  const last = new Map();
  let start = 0;
  let best = 0;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (last.has(ch) && last.get(ch) >= start) start = last.get(ch) + 1;
    last.set(ch, i);
    best = Math.max(best, i - start + 1);
  }
  return best;
}
""",
    ),
    _twin(
        "pat-merge-intervals", "mergeIntervals",
        "Each interval is a [start, end] pair, and the array is in no "
        "particular order. Join every group of overlapping intervals into "
        "one; intervals that only touch ([1, 2] and [2, 3]) count as "
        "overlapping. Return the result ordered by start. The array you "
        "were given must not change.",
        "mergeIntervals([[1, 3], [2, 6], [8, 10]]) is [[1, 6], [8, 10]]",
        """
function mergeIntervals(intervals) {
  const sorted = [...intervals].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const merged = [];
  for (const [start, end] of sorted) {
    const last = merged[merged.length - 1];
    if (last && start <= last[1]) last[1] = Math.max(last[1], end);
    else merged.push([start, end]);
  }
  return merged;
}
""",
        "Sort a COPY by start first (sort changes the array it is called "
        "on). Then each interval either starts inside the last merged one "
        "(stretch its end) or after it (a new one).",
    ),
    _twin(
        "pat-group-anagrams", "groupAnagrams",
        "Put words made of the same letters into one group. Return an "
        "array of groups: the words inside each group in alphabetical order "
        "(repeats kept), and the groups ordered by their first word. The "
        "array you were given must not change.",
        "groupAnagrams([\"tea\", \"tan\", \"eat\"]) is [[\"eat\", \"tea\"], [\"tan\"]]",
        """
function groupAnagrams(words) {
  const groups = new Map();
  for (const word of words) {
    const key = [...word].sort().join("");
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(word);
  }
  return [...groups.values()]
    .map((g) => g.sort())
    .sort((a, b) => (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0));
}
""",
        "Two words are anagrams exactly when their letters, sorted, are the "
        "same - so the sorted letters make a good Map key.",
    ),
    _twin(
        "pat-top-k-frequent", "topKFrequent",
        "Return the k values that appear most often, the most frequent "
        "first. When two values appear equally often, the smaller value "
        "comes first. If there are fewer than k different values, return "
        "them all; k of 0 gives an empty array.",
        "topKFrequent([1, 1, 1, 2, 2, 3], 2) is [1, 2]",
        """
function topKFrequent(nums, k) {
  const counts = new Map();
  for (const n of nums) counts.set(n, (counts.get(n) || 0) + 1);
  return [...counts.keys()]
    .sort((a, b) => counts.get(b) - counts.get(a) || a - b)
    .slice(0, Math.max(k, 0));
}
""",
        "Count first. Then sort the distinct values by two things at once: "
        "count (biggest first), then the value itself. sort() with no "
        "comparator sorts as text - give it one.",
    ),
    _twin(
        "pat-next-greater", "nextGreater",
        "For each number, find the first number to its right that is "
        "strictly bigger, and put that number in its place. Where there is "
        "none, put -1. Return the new array, the same length as the one you "
        "were given, which must not change.",
        "nextGreater([2, 1, 2, 4, 3]) is [4, 2, 4, -1, -1]",
        """
function nextGreater(nums) {
  const out = new Array(nums.length).fill(-1);
  const waiting = [];
  for (let i = 0; i < nums.length; i++) {
    while (waiting.length && nums[waiting[waiting.length - 1]] < nums[i]) {
      out[waiting.pop()] = nums[i];
    }
    waiting.push(i);
  }
  return out;
}
""",
    ),
    _twin(
        "pat-subsets", "powerSet",
        "The array holds different integers. Return every subset of it, "
        "the empty one and the whole array included. Write each subset in "
        "ascending order, and order the subsets the way a dictionary orders "
        "words: compare element by element, and a subset that is the start "
        "of another comes first. The array you were given must not change.",
        "powerSet([2, 1]) is [[], [1], [1, 2], [2]]",
        """
function powerSet(nums) {
  const items = [...nums].sort((a, b) => a - b);
  const out = [];
  const path = [];
  function walk(start) {
    out.push([...path]);
    for (let i = start; i < items.length; i++) {
      path.push(items[i]);
      walk(i + 1);
      path.pop();
    }
  }
  walk(0);
  return out;
}
""",
        "For each number there are two choices: leave it out or put it in. "
        "Sort a copy first; recording the path before each step deeper "
        "gives the order asked for.",
    ),
    _twin(
        "pat-min-coins", "minCoins",
        "You have unlimited coins of each value in the array. Return the "
        "fewest coins that add up to exactly amount, or -1 if it cannot be "
        "done. An amount of 0 needs 0 coins.",
        "minCoins([1, 3, 4], 6) is 2  (3 + 3)",
        """
function minCoins(coins, amount) {
  const best = new Array(amount + 1).fill(-1);
  best[0] = 0;
  for (let total = 1; total <= amount; total++) {
    for (const c of coins) {
      if (c <= total && best[total - c] >= 0) {
        if (best[total] < 0 || best[total - c] + 1 < best[total]) {
          best[total] = best[total - c] + 1;
        }
      }
    }
  }
  return best[amount];
}
""",
    ),
)
