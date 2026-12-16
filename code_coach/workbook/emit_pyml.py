"""Machine learning from scratch, in Python.

Ten pages that build the ideas under machine learning by hand, with nothing
but lists, loops and arithmetic (no numpy: the point is to see each step):
features and scaling, distance, k-nearest neighbours, training and test data,
the confusion matrix, a linear model and its error, fitting a line, gradient
descent, a perceptron, and k-means clustering.

Everything is deterministic: no random numbers, no files. Every number printed
with decimals is printed with a fixed number of places, so a float's last bits
never show.

The oracle never runs the Python it describes. It works each answer out
exactly, with fractions.Fraction (and whole-number square roots for distances
and standard deviations), then rounds the exact value. A row whose exact value
sits on a rounding tie, or within a hair of one (where float error could tip
it), is refused with ValueError, and so is a row where the program could print
two ways (equal distances, a tied vote, an empty cluster). The tests then hold
python to it.
"""

from __future__ import annotations

from fractions import Fraction as F
from math import isqrt

from code_coach.workbook.complexity import Cost
from code_coach.workbook.emit import NL, Shape

LANGUAGES: tuple[str, ...] = ("python",)

SHAPES: tuple[Shape, ...] = (
    Shape("py_ml_features", "data as features: a column's mean, min-max scaling, centring and z-scores"),
    Shape("py_ml_distance", "distance between examples: Euclidean, squared, Manhattan, the nearest point"),
    Shape("py_ml_knn", "k-nearest neighbours: sort by distance, take k, vote"),
    Shape("py_ml_split", "training and test data: a fixed split, folds, accuracy and a baseline"),
    Shape("py_ml_metrics", "the confusion matrix: true and false positives, precision, recall, F1"),
    Shape("py_ml_linear", "a linear model: predictions, residuals, mean squared and absolute error"),
    Shape("py_ml_fit", "fitting a line by least squares: slope, intercept, a prediction"),
    Shape("py_ml_gd", "gradient descent on mean squared error, a step at a time"),
    Shape("py_ml_perceptron", "a perceptron: a weighted sum, a threshold, and its learning rule"),
    Shape("py_ml_kmeans", "k-means clustering in one dimension: assign, update, repeat"),
)

SHAPE_IDS: tuple[str, ...] = tuple(s.id for s in SHAPES)

#: How long a program may be: a small program, not a project.
LIMIT = 12


def handles(shape: str) -> bool:
    return shape in SHAPE_IDS


# ── Small checks on what the program types ───────────────────

def _int(x) -> int:
    if isinstance(x, bool) or not isinstance(x, int):
        raise ValueError(f"{x!r}: a whole number")
    return x


def _ints(xs, minimum: int = 2) -> list[int]:
    xs = [_int(x) for x in xs]
    if len(xs) < minimum:
        raise ValueError("too few values")
    return xs


def _word(x) -> str:
    if not isinstance(x, str) or not x.isalpha() or not x.islower():
        raise ValueError(f"{x!r}: one lowercase word")
    return x


def _rate(x) -> str:
    """A learning rate, written as the program writes it ('0.05')."""
    if not isinstance(x, str) or F(x) <= 0 or F(x) >= 1:
        raise ValueError(f"{x!r}: a rate between 0 and 1, as text")
    return x


def _fit(lines) -> str:
    lines = [ln for ln in lines if ln is not None]
    if len(lines) > LIMIT:
        raise ValueError(f"{len(lines)} lines is too many")
    return NL.join(lines)


def _lit(v) -> str:
    return repr(v)


# ── Exact numbers, rounded the way the program prints them ───

#: How close to a tie an exact value may sit and still be printed: the
#: program's floats are off by far less than this, so they round the same way.
_GUARD = F(1, 10 ** 7)


def _fixed(x: F, d: int) -> str:
    """x to d places, as f'{x:.{d}f}' prints it - or ValueError at a tie."""
    x = F(x)
    m = abs(x) * 10 ** d
    whole = m.numerator // m.denominator
    rest = m - whole
    if abs(rest - F(1, 2)) < _GUARD:
        raise ValueError(f"{float(x)} sits on a rounding tie at {d} places")
    q = whole + (1 if rest > F(1, 2) else 0)
    if x < 0 and q == 0:
        raise ValueError("would print as -0")
    s = str(q).rjust(d + 1, "0")
    body = s[:-d] + "." + s[-d:] if d else s
    return ("-" if x < 0 else "") + body


def _root(x: F, d: int) -> str:
    """sqrt(x) to d places, from whole-number square roots only."""
    x = F(x)
    if x < 0:
        raise ValueError("negative")
    k = d + 8
    p, q = x.numerator, x.denominator
    t = isqrt(p * q * 10 ** (2 * k))
    lo, hi = F(t, q * 10 ** k), F(t + 1, q * 10 ** k)
    a, b = _fixed(lo, d), _fixed(hi, d)
    if a != b:
        raise ValueError("square root too close to a rounding tie")
    return a


def _signed_root(sign: int, x: F, d: int) -> str:
    """sign * sqrt(x) to d places."""
    if sign == 0:
        return _fixed(F(0), d)
    r = _root(x, d)
    if sign < 0:
        if set(r.replace(".", "")) == {"0"}:
            raise ValueError("would print as -0")
        return "-" + r
    return r


def _mean(xs) -> F:
    return F(sum(xs), len(xs))


def _sq(a, b) -> int:
    return sum((x - y) ** 2 for x, y in zip(a, b))


def _distinct(values, what: str = "distances") -> None:
    if len(set(values)) != len(values):
        raise ValueError(f"two {what} are equal, so the order is not decided")


# ── 1. Features ──────────────────────────────────────────────

def _features(a: dict) -> str:
    want = a["want"]
    if want in ("col_mean", "col_range"):
        rows = [_ints(r) for r in a["rows"]]
        col = _int(a["col"])
        out = ['print(f"{sum(col) / len(col):.2f}")' if want == "col_mean"
               else "print(min(col), max(col))"]
        return _fit([f"rows = {_lit(rows)}", f"col = [row[{col}] for row in rows]", *out])
    xs = _ints(a["values"], 3)
    head = [f"values = {_lit(xs)}"]
    if want == "minmax":
        return _fit([*head, "low, high = min(values), max(values)",
                     "scaled = [(x - low) / (high - low) for x in values]",
                     'print(" ".join(f"{s:.2f}" for s in scaled))'])
    if want == "center":
        return _fit([*head, "mean = sum(values) / len(values)",
                     'print(" ".join(f"{x - mean:.2f}" for x in values))'])
    if want == "zscore":
        return _fit([*head, "mean = sum(values) / len(values)",
                     "sd = (sum((x - mean) ** 2 for x in values) / len(values)) ** 0.5",
                     'print(" ".join(f"{(x - mean) / sd:.2f}" for x in values))'])
    raise ValueError(want)


def _features_out(a: dict) -> str:
    want = a["want"]
    if want in ("col_mean", "col_range"):
        rows = [_ints(r) for r in a["rows"]]
        col = [r[_int(a["col"])] for r in rows]
        if want == "col_mean":
            return _fixed(_mean(col), 2)
        return f"{min(col)} {max(col)}"
    xs = _ints(a["values"], 3)
    if want == "minmax":
        lo, hi = min(xs), max(xs)
        if lo == hi:
            raise ValueError("all the same")
        return " ".join(_fixed(F(x - lo, hi - lo), 2) for x in xs)
    m = _mean(xs)
    if want == "center":
        return " ".join(_fixed(x - m, 2) for x in xs)
    if want == "zscore":
        var = sum((x - m) ** 2 for x in xs) / len(xs)
        if var == 0:
            raise ValueError("no spread")
        # (x - m) / sqrt(var) = sign * sqrt((x - m)^2 / var)
        return " ".join(
            _signed_root((x > m) - (x < m), (x - m) ** 2 / var, 2) for x in xs)
    raise ValueError(want)


# ── 2. Distance ──────────────────────────────────────────────

def _pt(p) -> tuple:
    return tuple(_ints(p))


def _distance(a: dict) -> str:
    want = a["want"]
    if want in ("euclid", "squared", "manhattan"):
        p, q = _pt(a["p"]), _pt(a["q"])
        head = [f"p = {_lit(p)}", f"q = {_lit(q)}"]
        if want == "euclid":
            return _fit(["import math", *head, 'print(f"{math.dist(p, q):.3f}")'])
        if want == "squared":
            return _fit([*head, "print(sum((a - b) ** 2 for a, b in zip(p, q)))"])
        return _fit([*head, "print(sum(abs(a - b) for a, b in zip(p, q)))"])
    pts = [_pt(p) for p in a["points"]]
    query = _pt(a["query"])
    head = ["import math", f"points = {_lit(pts)}", f"query = {_lit(query)}"]
    if want == "nearest":
        return _fit([*head, "dists = [math.dist(p, query) for p in points]",
                     "best = dists.index(min(dists))",
                     "print(best, points[best])"])
    if want == "ranked":
        return _fit([*head,
                     "order = sorted(range(len(points)), key=lambda i: math.dist(points[i], query))",
                     'print(" ".join(str(i) for i in order))'])
    raise ValueError(want)


def _distance_out(a: dict) -> str:
    want = a["want"]
    if want in ("euclid", "squared", "manhattan"):
        p, q = _pt(a["p"]), _pt(a["q"])
        if len(p) != len(q):
            raise ValueError("points of different sizes")
        if want == "euclid":
            return _root(F(_sq(p, q)), 3)
        if want == "squared":
            return str(_sq(p, q))
        return str(sum(abs(x - y) for x, y in zip(p, q)))
    pts = [_pt(p) for p in a["points"]]
    query = _pt(a["query"])
    d = [_sq(p, query) for p in pts]
    _distinct(d)
    order = sorted(range(len(pts)), key=lambda i: d[i])
    if want == "nearest":
        best = order[0]
        return f"{best} {pts[best]!r}"
    if want == "ranked":
        return " ".join(str(i) for i in order)
    raise ValueError(want)


# ── 3. k-nearest neighbours ──────────────────────────────────

def _labelled(data) -> list[tuple]:
    out = []
    for row in data:
        *xy, label = row
        out.append((*_ints(xy), _word(label)))
    return out


_KNN_SORT = "near = sorted(data, key=lambda p: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)"


def _knn(a: dict) -> str:
    want = a["want"]
    data = _labelled(a["data"])
    k = _int(a["k"])
    head = [f"data = {_lit(data)}", f"k = {k}"]
    if want == "predict_many":
        qs = [_pt(q) for q in a["queries"]]
        return _fit([*head, f"for q in {_lit(qs)}:",
                     "    " + _KNN_SORT,
                     "    labels = [p[2] for p in near[:k]]",
                     "    print(q, max(set(labels), key=labels.count))"])
    q = _pt(a["query"])
    head.append(f"q = {_lit(q)}")
    head.append(_KNN_SORT)
    head.append("labels = [p[2] for p in near[:k]]")
    if want == "predict":
        return _fit([*head, "print(max(set(labels), key=labels.count))"])
    if want == "neighbours":
        return _fit([*head, 'print(" ".join(labels))'])
    if want == "votes":
        return _fit([*head, "for label in sorted(set(labels)):",
                     "    print(label, labels.count(label))"])
    raise ValueError(want)


def _knn_labels(data, q, k) -> list[str]:
    d = [(p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 for p in data]
    _distinct(d)
    if not 1 <= k <= len(data):
        raise ValueError("k out of range")
    order = sorted(range(len(data)), key=lambda i: d[i])
    return [data[i][2] for i in order[:k]]


def _winner(labels) -> str:
    counts = {w: labels.count(w) for w in set(labels)}
    top = max(counts.values())
    best = [w for w, c in counts.items() if c == top]
    if len(best) != 1:
        raise ValueError("a tied vote")
    return best[0]


def _knn_out(a: dict) -> str:
    want = a["want"]
    data = _labelled(a["data"])
    k = _int(a["k"])
    if want == "predict_many":
        return NL.join(f"{_pt(q)!r} {_winner(_knn_labels(data, _pt(q), k))}" for q in a["queries"])
    labels = _knn_labels(data, _pt(a["query"]), k)
    if want == "predict":
        return _winner(labels)
    if want == "neighbours":
        return " ".join(labels)
    if want == "votes":
        return NL.join(f"{w} {labels.count(w)}" for w in sorted(set(labels)))
    raise ValueError(want)


# ── 4. Training and test data ────────────────────────────────

def _split(a: dict) -> str:
    want = a["want"]
    if want in ("split", "fold"):
        rows = _ints(a["rows"], 4)
        if want == "split":
            n = _int(a["n"])
            return _fit([f"rows = {_lit(rows)}", f"test = rows[::{n}]",
                         f"train = [r for i, r in enumerate(rows) if i % {n} != 0]",
                         "print(len(train), len(test))", "print(test)"])
        k, i = _int(a["k"]), _int(a["i"])
        return _fit([f"rows = {_lit(rows)}", f"k, i = {k}, {i}", "test = rows[i::k]",
                     "train = [r for j, r in enumerate(rows) if j % k != i]",
                     "print(test)", "print(train)"])
    labels = [_word(w) for w in a["labels"]]
    if want == "baseline":
        train = [_word(w) for w in a["train"]]
        return _fit([f"train = {_lit(train)}", f"test = {_lit(labels)}",
                     "guess = max(set(train), key=train.count)",
                     "right = sum(1 for t in test if t == guess)",
                     'print(guess, f"{100 * right / len(test):.1f}%")'])
    preds = [_word(w) for w in a["preds"]]
    head = [f"labels = {_lit(labels)}", f"preds = {_lit(preds)}"]
    if want == "accuracy":
        return _fit([*head, "right = sum(1 for t, p in zip(labels, preds) if t == p)",
                     'print(f"{100 * right / len(labels):.1f}%")'])
    if want == "wrong":
        return _fit([*head, "print([i for i, (t, p) in enumerate(zip(labels, preds)) if t != p])"])
    raise ValueError(want)


def _split_out(a: dict) -> str:
    want = a["want"]
    if want == "split":
        rows, n = _ints(a["rows"], 4), _int(a["n"])
        if n < 2:
            raise ValueError("n of 2 or more")
        test = [r for i, r in enumerate(rows) if i % n == 0]
        return f"{len(rows) - len(test)} {len(test)}" + NL + repr(test)
    if want == "fold":
        rows, k, i = _ints(a["rows"], 4), _int(a["k"]), _int(a["i"])
        if not 0 <= i < k:
            raise ValueError("fold out of range")
        return (repr([r for j, r in enumerate(rows) if j % k == i]) + NL
                + repr([r for j, r in enumerate(rows) if j % k != i]))
    labels = [_word(w) for w in a["labels"]]
    if want == "baseline":
        guess = _winner([_word(w) for w in a["train"]])
        right = sum(1 for t in labels if t == guess)
        return f"{guess} {_fixed(F(100 * right, len(labels)), 1)}%"
    preds = [_word(w) for w in a["preds"]]
    if len(preds) != len(labels):
        raise ValueError("lengths differ")
    if want == "accuracy":
        right = sum(1 for t, p in zip(labels, preds) if t == p)
        return _fixed(F(100 * right, len(labels)), 1) + "%"
    if want == "wrong":
        return repr([i for i, (t, p) in enumerate(zip(labels, preds)) if t != p])
    raise ValueError(want)


# ── 5. The confusion matrix ──────────────────────────────────

_COUNTS = [
    "tp = sum(1 for a, p in zip(actual, predicted) if a == 1 and p == 1)",
    "fp = sum(1 for a, p in zip(actual, predicted) if a == 0 and p == 1)",
    "fn = sum(1 for a, p in zip(actual, predicted) if a == 1 and p == 0)",
]


def _bits(xs) -> list[int]:
    xs = _ints(xs, 4)
    if set(xs) - {0, 1}:
        raise ValueError("0s and 1s only")
    return xs


def _metrics(a: dict) -> str:
    want = a["want"]
    head = [f"actual = {_lit(_bits(a['actual']))}", f"predicted = {_lit(_bits(a['predicted']))}"]
    if want == "counts":
        return _fit([*head, *_COUNTS,
                     "tn = sum(1 for a, p in zip(actual, predicted) if a == 0 and p == 0)",
                     "print(tp, fp, fn, tn)"])
    if want == "accuracy":
        return _fit([*head, "right = sum(1 for a, p in zip(actual, predicted) if a == p)",
                     'print(f"{right / len(actual):.2f}")'])
    if want == "precision":
        return _fit([*head, _COUNTS[0], _COUNTS[1], 'print(f"{tp / (tp + fp):.2f}")'])
    if want == "recall":
        return _fit([*head, _COUNTS[0], _COUNTS[2], 'print(f"{tp / (tp + fn):.2f}")'])
    if want == "f1":
        return _fit([*head, *_COUNTS, "precision = tp / (tp + fp)", "recall = tp / (tp + fn)",
                     'print(f"{2 * precision * recall / (precision + recall):.2f}")'])
    raise ValueError(want)


def _metrics_out(a: dict) -> str:
    want = a["want"]
    act, pred = _bits(a["actual"]), _bits(a["predicted"])
    if len(act) != len(pred):
        raise ValueError("lengths differ")
    pairs = list(zip(act, pred))
    tp, fp = pairs.count((1, 1)), pairs.count((0, 1))
    fn, tn = pairs.count((1, 0)), pairs.count((0, 0))
    if want == "counts":
        return f"{tp} {fp} {fn} {tn}"
    if want == "accuracy":
        return _fixed(F(tp + tn, len(act)), 2)
    if tp == 0:
        raise ValueError("no true positives: a zero or a division by zero")
    p, r = F(tp, tp + fp), F(tp, tp + fn)
    if want == "precision":
        return _fixed(p, 2)
    if want == "recall":
        return _fixed(r, 2)
    if want == "f1":
        return _fixed(2 * p * r / (p + r), 2)
    raise ValueError(want)


# ── 6. A linear model ────────────────────────────────────────

def _linear(a: dict) -> str:
    want = a["want"]
    xs, ys = _ints(a["xs"]), _ints(a["ys"])
    head = [f"xs = {_lit(xs)}", f"ys = {_lit(ys)}"]
    if want == "better":
        m1, m2 = tuple(_ints(a["m1"])), tuple(_ints(a["m2"]))
        return _fit([*head,
                     "def mse(w, b):",
                     "    return sum((w * x + b - y) ** 2 for x, y in zip(xs, ys)) / len(xs)",
                     f"first, second = mse(*{m1!r}), mse(*{m2!r})",
                     'print("first" if first < second else "second")'])
    w, b = _int(a["w"]), _int(a["b"])
    head.append(f"w, b = {w}, {b}")
    head.append("preds = [w * x + b for x in xs]")
    if want == "predict":
        return _fit([*head, 'print(" ".join(str(p) for p in preds))'])
    if want == "residuals":
        return _fit([*head, "print([y - p for y, p in zip(ys, preds)])"])
    if want == "mse":
        return _fit([*head, "mse = sum((p - y) ** 2 for p, y in zip(preds, ys)) / len(ys)",
                     'print(f"{mse:.2f}")'])
    if want == "mae":
        return _fit([*head, "mae = sum(abs(p - y) for p, y in zip(preds, ys)) / len(ys)",
                     'print(f"{mae:.2f}")'])
    raise ValueError(want)


def _linear_out(a: dict) -> str:
    want = a["want"]
    xs, ys = _ints(a["xs"]), _ints(a["ys"])
    if len(xs) != len(ys):
        raise ValueError("lengths differ")

    def mse(w, b):
        return F(sum((w * x + b - y) ** 2 for x, y in zip(xs, ys)), len(xs))

    if want == "better":
        e1, e2 = mse(*_ints(a["m1"])), mse(*_ints(a["m2"]))
        if e1 == e2:
            raise ValueError("equally good")
        return "first" if e1 < e2 else "second"
    w, b = _int(a["w"]), _int(a["b"])
    preds = [w * x + b for x in xs]
    if want == "predict":
        return " ".join(str(p) for p in preds)
    if want == "residuals":
        return repr([y - p for y, p in zip(ys, preds)])
    if want == "mse":
        return _fixed(mse(w, b), 2)
    if want == "mae":
        return _fixed(F(sum(abs(p - y) for p, y in zip(preds, ys)), len(ys)), 2)
    raise ValueError(want)


# ── 7. Fitting a line ────────────────────────────────────────

_FIT = [
    "mx, my = sum(xs) / len(xs), sum(ys) / len(ys)",
    "slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)",
    "intercept = my - slope * mx",
]


def _fitline(a: dict) -> str:
    want = a["want"]
    head = [f"xs = {_lit(_ints(a['xs'], 3))}", f"ys = {_lit(_ints(a['ys'], 3))}", *_FIT]
    if want == "slope":
        return _fit([*head, 'print(f"{slope:.3f}")'])
    if want == "intercept":
        return _fit([*head, 'print(f"{intercept:.3f}")'])
    if want == "line":
        return _fit([*head, 'print(f"y = {slope:.2f} * x + {intercept:.2f}")'])
    if want == "predict":
        return _fit([*head, f'print(f"{{slope * {_int(a["x"])} + intercept:.2f}}")'])
    raise ValueError(want)


def _fitline_out(a: dict) -> str:
    want = a["want"]
    xs, ys = _ints(a["xs"], 3), _ints(a["ys"], 3)
    if len(xs) != len(ys) or len(set(xs)) < 2:
        raise ValueError("need matching lists and at least two different x")
    mx, my = _mean(xs), _mean(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    intercept = my - slope * mx
    if want == "slope":
        return _fixed(slope, 3)
    if want == "intercept":
        return _fixed(intercept, 3)
    if want == "line":
        if intercept < 0:
            raise ValueError("a negative intercept prints as '+ -'")
        return f"y = {_fixed(slope, 2)} * x + {_fixed(intercept, 2)}"
    if want == "predict":
        return _fixed(slope * _int(a["x"]) + intercept, 2)
    raise ValueError(want)


# ── 8. Gradient descent ──────────────────────────────────────

def _gd(a: dict) -> str:
    want = a["want"]
    xs, ys = _ints(a["xs"]), _ints(a["ys"])
    head = [f"xs = {_lit(xs)}", f"ys = {_lit(ys)}"]
    if want == "gradient":
        w, b = _int(a["w"]), _int(a["b"])
        return _fit([*head, f"w, b = {w}, {b}",
                     "errs = [w * x + b - y for x, y in zip(xs, ys)]",
                     "dw = 2 * sum(e * x for e, x in zip(errs, xs)) / len(xs)",
                     "db = 2 * sum(errs) / len(xs)",
                     'print(f"{dw:.3f} {db:.3f}")'])
    lr, steps = _rate(a["lr"]), _int(a["steps"])
    if want == "no_bias":
        return _fit([*head, f"w, lr = 0.0, {lr}", f"for step in range({steps}):",
                     "    dw = 2 * sum((w * x - y) * x for x, y in zip(xs, ys)) / len(xs)",
                     "    w = w - lr * dw",
                     'print(f"{w:.4f}")'])
    body = [*head, f"w, b, lr = 0.0, 0.0, {lr}", f"for step in range({steps}):",
            "    errs = [w * x + b - y for x, y in zip(xs, ys)]"]
    if want == "losses":
        body.append('    print(f"{sum(e * e for e in errs) / len(errs):.3f}")')
    body += ["    dw = 2 * sum(e * x for e, x in zip(errs, xs)) / len(xs)",
             "    db = 2 * sum(errs) / len(xs)",
             "    w, b = w - lr * dw, b - lr * db"]
    if want == "after":
        body.append('print(f"{w:.4f} {b:.4f}")')
    elif want != "losses":
        raise ValueError(want)
    return _fit(body)


def _gd_out(a: dict) -> str:
    want = a["want"]
    xs, ys = _ints(a["xs"]), _ints(a["ys"])
    n = len(xs)
    if n != len(ys):
        raise ValueError("lengths differ")
    if want == "gradient":
        w, b = _int(a["w"]), _int(a["b"])
        errs = [w * x + b - y for x, y in zip(xs, ys)]
        return f"{_fixed(F(2 * sum(e * x for e, x in zip(errs, xs)), n), 3)} {_fixed(F(2 * sum(errs), n), 3)}"
    lr, steps = F(_rate(a["lr"])), _int(a["steps"])
    if not 1 <= steps <= 6:
        raise ValueError("1 to 6 steps")
    if want == "no_bias":
        w = F(0)
        for _ in range(steps):
            w -= lr * F(2 * 1, n) * sum((w * x - y) * x for x, y in zip(xs, ys))
        return _fixed(w, 4)
    w = b = F(0)
    losses = []
    for _ in range(steps):
        errs = [w * x + b - y for x, y in zip(xs, ys)]
        losses.append(_fixed(sum(e * e for e in errs) / n, 3))
        dw = 2 * sum(e * x for e, x in zip(errs, xs)) / n
        db = 2 * sum(errs) / n
        w, b = w - lr * dw, b - lr * db
    if want == "losses":
        return NL.join(losses)
    return f"{_fixed(w, 4)} {_fixed(b, 4)}"


# ── 9. A perceptron ──────────────────────────────────────────

_FIRE = "1 if sum(wi * xi for wi, xi in zip(w, x)) + b > 0 else 0"


def _samples(data) -> list[tuple]:
    out = []
    for x, t in data:
        if t not in (0, 1):
            raise ValueError("targets are 0 or 1")
        out.append((tuple(_ints(x)), t))
    return out


def _perceptron(a: dict) -> str:
    want = a["want"]
    if want == "output":
        w, b = _ints(a["w"]), _int(a["b"])
        xs = [tuple(_ints(x)) for x in a["inputs"]]
        return _fit([f"w, b = {_lit(w)}, {b}", f"for x in {_lit(xs)}:",
                     f"    print(x, {_FIRE})"])
    data = _samples(a["data"])
    size = len(data[0][0])
    head = [f"data = {_lit(data)}", f"w, b = {[0] * size!r}, 0"]
    loop = ["    for x, t in data:",
            f"        out = {_FIRE}",
            "        err = t - out",
            "        w = [wi + err * xi for wi, xi in zip(w, x)]",
            "        b = b + err"]
    if want == "train":
        return _fit([*head, f"for epoch in range({_int(a['epochs'])}):", *loop, "print(w, b)"])
    if want == "mistakes":
        loop.insert(3, "        mistakes += err != 0")
        return _fit([*head, f"for epoch in range({_int(a['epochs'])}):", "    mistakes = 0",
                     *loop, "    print(mistakes)"])
    raise ValueError(want)


def _perceptron_out(a: dict) -> str:
    want = a["want"]

    def fire(w, b, x):
        return 1 if sum(wi * xi for wi, xi in zip(w, x)) + b > 0 else 0

    if want == "output":
        w, b = _ints(a["w"]), _int(a["b"])
        return NL.join(f"{tuple(_ints(x))!r} {fire(w, b, _ints(x))}" for x in a["inputs"])
    data = _samples(a["data"])
    epochs = _int(a["epochs"])
    if not 1 <= epochs <= 10:
        raise ValueError("1 to 10 epochs")
    w, b = [0] * len(data[0][0]), 0
    lines = []
    for _ in range(epochs):
        mistakes = 0
        for x, t in data:
            err = t - fire(w, b, x)
            mistakes += err != 0
            w = [wi + err * xi for wi, xi in zip(w, x)]
            b += err
        lines.append(str(mistakes))
    if want == "mistakes":
        return NL.join(lines)
    return f"{w!r} {b}"


# ── 10. k-means ──────────────────────────────────────────────

def _kmeans(a: dict) -> str:
    want = a["want"]
    pts = _ints(a["points"], 4)
    cs = _ints(a["centroids"], 2)
    head = [f"points = {_lit(pts)}", f"centroids = {_lit([float(c) for c in cs])}"]
    assign = "near = [min(range(len(centroids)), key=lambda j: abs(p - centroids[j])) for p in points]"
    update = ("[sum(p for p, n in zip(points, near) if n == j) / near.count(j) "
              "for j in range(len(centroids))]")
    if want == "assign":
        return _fit([*head, assign, "print(near)"])
    if want == "sizes":
        return _fit([*head, assign, 'print(" ".join(str(near.count(j)) for j in range(len(centroids))))'])
    if want == "update":
        return _fit([*head, assign, f"centroids = {update}",
                     'print(" ".join(f"{c:.2f}" for c in centroids))'])
    if want == "converge":
        return _fit([*head, "rounds = 0", "while True:", "    " + assign,
                     f"    new = {update}", "    if new == centroids:", "        break",
                     "    centroids, rounds = new, rounds + 1",
                     'print(rounds, " ".join(f"{c:.2f}" for c in centroids))'])
    raise ValueError(want)


def _kmeans_out(a: dict) -> str:
    want = a["want"]
    pts = _ints(a["points"], 4)
    cs = [F(c) for c in _ints(a["centroids"], 2)]

    def assign(cs):
        out = []
        for p in pts:
            d = [abs(p - c) for c in cs]
            if d.count(min(d)) > 1:
                raise ValueError("a point halfway between two centroids")
            out.append(d.index(min(d)))
        return out

    def update(cs, near):
        new = []
        for j in range(len(cs)):
            mine = [p for p, n in zip(pts, near) if n == j]
            if not mine:
                raise ValueError("an empty cluster")
            new.append(_mean(mine))
        return new

    near = assign(cs)
    if want == "assign":
        return repr(near)
    if want == "sizes":
        return " ".join(str(near.count(j)) for j in range(len(cs)))
    if want == "update":
        return " ".join(_fixed(c, 2) for c in update(cs, near))
    if want == "converge":
        rounds = 0
        while True:
            new = update(cs, assign(cs))
            if new == cs:
                break
            cs, rounds = new, rounds + 1
            if rounds > 20:
                raise ValueError("does not settle")
        return f"{rounds} " + " ".join(_fixed(c, 2) for c in cs)
    raise ValueError(want)


# ── Dispatch ─────────────────────────────────────────────────

_BUILDERS = {
    "py_ml_features": _features,
    "py_ml_distance": _distance,
    "py_ml_knn": _knn,
    "py_ml_split": _split,
    "py_ml_metrics": _metrics,
    "py_ml_linear": _linear,
    "py_ml_fit": _fitline,
    "py_ml_gd": _gd,
    "py_ml_perceptron": _perceptron,
    "py_ml_kmeans": _kmeans,
}

_ORACLES = {
    "py_ml_features": _features_out,
    "py_ml_distance": _distance_out,
    "py_ml_knn": _knn_out,
    "py_ml_split": _split_out,
    "py_ml_metrics": _metrics_out,
    "py_ml_linear": _linear_out,
    "py_ml_fit": _fitline_out,
    "py_ml_gd": _gd_out,
    "py_ml_perceptron": _perceptron_out,
    "py_ml_kmeans": _kmeans_out,
}


def solution(language: str, shape: str, args: dict) -> str | None:
    if language not in LANGUAGES:
        return None
    build = _BUILDERS.get(shape)
    return build(args) if build else None


def expected_output(shape: str, args: dict, value=None) -> str:
    oracle = _ORACLES.get(shape)
    if oracle is None:
        raise KeyError(shape)
    return oracle(args)


# ── Complexity notes ─────────────────────────────────────────

NOTES: dict[str, Cost] = {
    "py_ml_features": Cost(
        "O(n)",
        "One pass over the n values to find the mean, the smallest and the largest, and one "
        "more to scale each value. A z-score needs the standard deviation first, which is "
        "another pass: still linear."),
    "py_ml_distance": Cost(
        "O(n d)",
        "A distance between two points of d numbers is d subtractions. Finding the nearest of "
        "n points is n distances; ranking them all adds a sort, O(n log n)."),
    "py_ml_knn": Cost(
        "O(n log n)",
        "k-nearest neighbours has no training step: every prediction measures the distance to "
        "all n stored examples and sorts them. That is why it is slow on big data, and why real "
        "libraries use trees or approximate search to avoid looking at every point."),
    "py_ml_split": Cost(
        "O(n)",
        "Slicing and one pass with enumerate: each row is looked at once."),
    "py_ml_metrics": Cost(
        "O(n)",
        "Each count is one pass over the n pairs of actual and predicted labels."),
    "py_ml_linear": Cost(
        "O(n)",
        "A prediction is one multiplication and one addition per example; the error is one "
        "pass over the n predictions."),
    "py_ml_fit": Cost(
        "O(n)",
        "Least squares for one input has a closed form: the means, then two sums over the n "
        "points. No searching, no repeating."),
    "py_ml_gd": Cost(
        "O(s n)",
        "Each of the s steps looks at all n examples to work out the gradient. Real training "
        "takes many thousands of steps, which is why it uses mini-batches: a few examples a step."),
    "py_ml_perceptron": Cost(
        "O(e n d)",
        "Each of the e epochs visits all n examples, and each prediction is a weighted sum of d "
        "inputs."),
    "py_ml_kmeans": Cost(
        "O(r n k)",
        "Each of the r rounds measures every one of the n points against each of the k "
        "centroids, then averages the clusters. It usually settles in a few rounds."),
}


def for_shape(shape: str) -> Cost | None:
    return NOTES.get(shape)
