"""Stack and Queue Problems: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 132

DECK = Deck(
    id="py-stack-queue",
    title="Stack and Queue Problems",
    language="python",
    blurb="Reverse Polish, paths, decoding, monotonic stacks, deques and the classic interview twists.",
    slides=(
        Slide(
            title="Reverse Polish notation",
            text="Numbers go on a stack. An operator pops the top two, applies itself, and pushes the result. The first popped is the right-hand operand.",
            code=r"""from operator import add, sub, mul
ops = {"+": add, "-": sub, "*": mul}
stack = []
for t in "2 1 + 3 *".split():
    if t in ops: b = stack.pop(); stack.append(ops[t](stack.pop(), b))
    else: stack.append(int(t))
print(stack)""",
            output="[9]",
            point="Pop right operand first, then left.",
        ),
        Slide(
            title="Simplify a Unix path",
            text="Split on '/'. Ignore empty parts and '.', go back one level on '..' by popping, and push everything else.",
            code=r"""stack = []
for part in "/a/./b/../../c/".split("/"):
    if part == "..":
        if stack: stack.pop()
    elif part and part != ".": stack.append(part)
print("/" + "/".join(stack))""",
            output="/c",
            point="'..' is a pop; a name is a push.",
        ),
        Slide(
            title="Decode string 3[a2[c]]",
            text="On '[' save the text so far and the repeat count, then start fresh. On ']' pop them and glue back: saved text plus the new text repeated count times.",
            code=r"""stack, cur, num = [], "", 0
for ch in "3[a2[c]]":
    if ch.isdigit(): num = num * 10 + int(ch)
    elif ch == "[": stack.append((cur, num)); cur, num = "", 0
    elif ch == "]": prev, k = stack.pop(); cur = prev + cur * k
    else: cur += ch
print(cur)""",
            output="accaccacc",
            point="Nesting means a stack: save state on [, restore on ].",
        ),
        Slide(
            title="Daily temperatures",
            text="Keep a stack of days still waiting for a warmer one. When today is warmer than the day on top, that day's wait is the gap, so pop it and record the difference.",
            code=r"""t = [73, 74, 75, 71, 69, 72, 76, 73]
res, st = [0] * len(t), []
for i, x in enumerate(t):
    while st and t[st[-1]] < x:
        j = st.pop(); res[j] = i - j
    st.append(i)
print(res)""",
            output="[1, 1, 4, 2, 1, 1, 0, 0]",
            point="A monotonic stack answers 'next bigger' in O(n).",
        ),
        Slide(
            title="Largest rectangle in a histogram",
            text="Keep bars in a stack of rising heights. When a shorter bar arrives, pop taller ones and measure each as a rectangle that reaches back to the bar below it on the stack. A 0 at the end flushes the rest.",
            code=r"""h = [2, 1, 5, 6, 2, 3, 0]
st, best = [], 0
for i, x in enumerate(h):
    while st and h[st[-1]] >= x:
        height = h[st.pop()]
        left = st[-1] if st else -1
        best = max(best, height * (i - left - 1))
    st.append(i)
print(best)""",
            output="10",
            point="Pop when a bar ends the rectangle that taller bars started.",
        ),
        Slide(
            title="Min stack",
            text="Store each value together with the smallest value so far. Then the minimum is always on top, and popping restores the old minimum for free.",
            code=r"""class MinStack:
    def __init__(self): self.s = []
    def push(self, x): self.s.append((x, min(x, self.s[-1][1]) if self.s else x))
    def pop(self): self.s.pop()
    def min(self): return self.s[-1][1]
m = MinStack()
for x in (5, 3, 7): m.push(x)
print(m.min())
m.pop(); m.pop()
print(m.min())""",
            output="3\n5",
            point="Keep the running minimum next to each entry.",
        ),
        Slide(
            title="A queue from two stacks",
            text="Push onto the 'in' stack. To pop, if the 'out' stack is empty, pour 'in' into it, which reverses the order; then pop from 'out'. Each item moves at most once.",
            code=r"""class Q:
    def __init__(self): self.a, self.b = [], []
    def push(self, x): self.a.append(x)
    def pop(self):
        if not self.b: self.b, self.a = self.a[::-1], []
        return self.b.pop()
q = Q()
for x in (1, 2, 3): q.push(x)
print(q.pop(), q.pop())
q.push(4); print(q.pop(), q.pop())""",
            output="1 2\n3 4",
            point="Reversing twice restores first-in, first-out.",
        ),
        Slide(
            title="Sliding window maximum",
            text="A deque holds indexes whose values decrease from front to back. Drop smaller values from the back as a new one arrives, drop the front when it leaves the window, and the front is the maximum.",
            code=r"""from collections import deque
nums, k = [1, 3, -1, -3, 5, 3, 6, 7], 3
dq, out = deque(), []
for i, x in enumerate(nums):
    while dq and nums[dq[-1]] <= x: dq.pop()
    dq.append(i)
    if dq[0] <= i - k: dq.popleft()
    if i >= k - 1: out.append(nums[dq[0]])
print(out)""",
            output="[3, 3, 5, 5, 6, 7]",
            point="A decreasing deque keeps the window's maximum at the front.",
        ),
        Slide(
            title="BFS level order with a queue",
            text="Process the queue one whole level at a time: note its size, pop that many items, and add their children to the back. Each pass over the size is one level.",
            code=r"""from collections import deque
kids = {1: [2, 3], 2: [4], 3: [5, 6]}
q, levels = deque([1]), []
while q:
    level = []
    for _ in range(len(q)):
        x = q.popleft(); level.append(x); q.extend(kids.get(x, []))
    levels.append(level)
print(levels)""",
            output="[[1], [2, 3], [4, 5, 6]]",
            point="Take len(q) first, then pop exactly that many.",
        ),
        Slide(
            title="Asteroid collision",
            text="Positive moves right, negative left. A collision only happens when the top of the stack moves right and the new one moves left. The smaller one explodes; equal sizes both vanish.",
            code=r"""def collide(a):
    st = []
    for x in a:
        while st and x < 0 < st[-1]:
            if st[-1] < -x: st.pop(); continue
            if st[-1] == -x: st.pop()
            break
        else: st.append(x)
    return st
print(collide([5, 10, -5]), collide([8, -8]), collide([10, 2, -5]))""",
            output="[5, 10] [] [10]",
            point="while-else: the else runs only if the loop was not broken.",
        ),
        Slide(
            title="Remove adjacent duplicates",
            text="Walk the string with a stack. If the new letter equals the top, pop; otherwise push. Chains such as abba disappear completely.",
            code=r"""st = []
for ch in "abbaca":
    if st and st[-1] == ch: st.pop()
    else: st.append(ch)
print("".join(st))""",
            output="ca",
            point="Compare with the top; equal means cancel.",
        ),
        Slide(
            title="Basic calculator with brackets",
            text="Keep a running result and a sign. On '(' push the result and sign and start fresh; on ')' finish the group and combine it with the saved result using the saved sign.",
            code=r"""res, sign, num, st = 0, 1, 0, []
for ch in "1-(2+3)-4":
    if ch.isdigit(): num = num * 10 + int(ch)
    elif ch in "+-": res += sign * num; num = 0; sign = 1 if ch == "+" else -1
    elif ch == "(": st.append((res, sign)); res, sign = 0, 1
    elif ch == ")":
        res += sign * num; num = 0
        prev, s = st.pop(); res = prev + s * res
print(res + sign * num)""",
            output="-8",
            point="A bracket is a fresh sub-calculation on the stack.",
        ),
        Slide(
            title="Next greater in a circular array",
            text="Walk the array twice (index modulo n) so the end can wrap to the start. Push indexes only on the first pass; later values resolve the ones still waiting.",
            code=r"""nums = [1, 2, 1]
n = len(nums)
res, st = [-1] * n, []
for i in range(2 * n):
    x = nums[i % n]
    while st and nums[st[-1]] < x: res[st.pop()] = x
    if i < n: st.append(i)
print(res)""",
            output="[2, -1, 2]",
            point="Circular means loop 2n times with i % n.",
        ),
        Slide(
            title="A stack for undo",
            text="Before every change, push the old state. Undo is just a pop that brings the previous state back. Editors, browsers and games all work this way.",
            code=r"""text, undo = "", []
for word in ("hi ", "there ", "you"):
    undo.append(text); text += word
print(repr(text))
for _ in range(2): text = undo.pop(); print(repr(text))""",
            output="'hi there you'\n'hi there '\n'hi '",
            point="Save before you change; undo is a pop.",
        ),
        Slide(
            title="Recent calls: a queue of times",
            text="Keep the times of recent requests in a queue. When a new one arrives, drop times from the front that are older than 3000 ms; what remains is the count in the window.",
            code=r"""from collections import deque
q, out = deque(), []
for t in (1, 100, 3001, 3002):
    q.append(t)
    while q[0] < t - 3000: q.popleft()
    out.append(len(q))
print(out)""",
            output="[1, 2, 3, 3]",
            point="Old items leave from the front, new ones join at the back.",
        ),
    ),
)
