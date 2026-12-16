"""Pages 372-381: machine learning from scratch, in Python.

Added 2026-12-16 at the user's request ("I think we should add some machine
learning lessons and then add that to the quests"). The app has no numpy, and
that suits the aim: every idea is built by hand from lists, loops and
arithmetic, so what a library would hide is on the page. In order: data as
features, distance, k-nearest neighbours, training and test data, the
confusion matrix, a linear model and its error, fitting a line, gradient
descent, a perceptron, and k-means.

The exercises' numbers are dealt from a seeded random source, so they are the
same on every run and every machine, and every row is put to the oracle in
emit_pyml before it is kept: a row that would land on a rounding tie, a tied
vote, two equal distances or an empty cluster is dealt again. Exercise ids
are the page id and the row's position, so changing a seed changes the
numbers an id stands for: don't, once people have answers saved.

Python only, numbered after the data pages (362-371). Registration decides
the final numbers, so only _FIRST below has to change.
"""

from __future__ import annotations

import random

from code_coach.workbook import Exercise, Page
from code_coach.workbook import emit_pyml

PYTHON = ("python",)

#: The number of the first page; the other nine follow it.
_FIRST = 372

#: Exercises a page.
_PER_PAGE = 20


def _page(page_id, number, name, teaches, example, shape, rows) -> Page:
    rows = tuple(rows)
    if len(rows) != _PER_PAGE:
        raise ValueError(f"{page_id}: {len(rows)} rows")
    return Page(
        id=page_id,
        number=number,
        name=name,
        teaches=teaches,
        example=example,
        exercises=tuple(
            Exercise(id=f"{page_id}-{i + 1:02d}", prompt=prompt, shape=shape, args=args)
            for i, (prompt, args) in enumerate(rows)
        ),
        languages=PYTHON,
        tier="intermediate",
    )


def _deal(shape: str, seed: int, plan, make, say):
    """For each `want` in `plan`, deal args with make(rng, want) until the
    oracle accepts them, then word the prompt with say(args)."""
    rng = random.Random(seed)
    out = []
    seen: set[str] = set()
    for want in plan:
        for _ in range(500):
            args = {"want": want, **make(rng, want)}
            try:
                emit_pyml.expected_output(shape, args)
                emit_pyml.solution("python", shape, args)
            except ValueError:
                continue
            if say(args) in seen:
                continue
            seen.add(say(args))
            break
        else:
            raise ValueError(f"{shape} {want}: no row found")
        out.append((say(args), args))
    return out


def _nums(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


# ── 372. Features ────────────────────────────────────────────

def _features_make(rng, want):
    if want in ("col_mean", "col_range"):
        n = rng.randint(4, 6)
        return {"rows": [[rng.randint(50, 200), rng.randint(1, 5)] for _ in range(n)],
                "col": rng.randint(0, 1)}
    return {"values": _nums(rng, rng.randint(4, 6), 0, 40)}


_COLS = {0: "the first column (size)", 1: "the second column (rooms)"}


def _features_say(a):
    w = a["want"]
    if w == "col_mean":
        return (f"Each row of {a['rows']} is one house: its size and its number of rooms. Take "
                f"{_COLS[a['col']]} as a list and print its mean with two decimals.")
    if w == "col_range":
        return (f"Each row of {a['rows']} is one house: its size and its number of rooms. Print the "
                f"smallest and the largest value in {_COLS[a['col']]}, separated by a space.")
    v = a["values"]
    if w == "minmax":
        return (f"Min-max scale the feature {v}: subtract the smallest value and divide by (largest "
                f"- smallest), so everything lands between 0 and 1. Print the scaled values with "
                f"two decimals, separated by spaces.")
    if w == "center":
        return (f"Centre the feature {v}: subtract its mean from every value. Print the results "
                f"with two decimals, separated by spaces.")
    return (f"Standardise the feature {v}: for each value print (value - mean) / standard deviation "
            f"with two decimals, separated by spaces. Use the population standard deviation: the "
            f"square root of the mean of the squared differences from the mean.")


FEATURES_PAGE = _page(
    "py-ml-features", _FIRST, "Machine learning: data as features",
    "Machine learning starts with a table. Each row is one EXAMPLE (one house, one email, "
    "one patient) and each column is a FEATURE: a number that describes it (size, number of "
    "rooms). A model only ever sees these numbers. Features on very different scales cause "
    "trouble: a size of 150 swamps a room count of 3 in any calculation that adds them up. "
    "So features are often rescaled first. MIN-MAX SCALING maps the smallest value to 0 and "
    "the largest to 1: (x - min) / (max - min). CENTRING subtracts the mean, so the values "
    "sit around 0. STANDARDISING (a z-score) centres and then divides by the standard "
    "deviation, so a value of 1.0 means 'one standard deviation above average'. To take one "
    "column out of a list of rows: col = [row[1] for row in rows].",
    "rows = [[120, 3], [80, 2]]; col = [row[0] for row in rows] gives [120, 80]; "
    "for values [0, 5, 10], min-max scaling gives 0.00 0.50 1.00 and centring gives "
    "-5.00 0.00 5.00",
    "py_ml_features",
    _deal("py_ml_features", 3721,
          ["col_mean"] * 4 + ["col_range"] * 3 + ["minmax"] * 5 + ["center"] * 4 + ["zscore"] * 4,
          _features_make, _features_say),
)


# ── 373. Distance ────────────────────────────────────────────

def _point(rng, d=2):
    return [rng.randint(0, 9) for _ in range(d)]


def _distance_make(rng, want):
    if want in ("euclid", "squared", "manhattan"):
        d = rng.choice([2, 2, 3])
        return {"p": _point(rng, d), "q": _point(rng, d)}
    return {"points": [_point(rng) for _ in range(rng.randint(4, 5))], "query": _point(rng)}


def _tup(p):
    return repr(tuple(p))


def _distance_say(a):
    w = a["want"]
    if w == "euclid":
        return (f"Print the straight-line (Euclidean) distance between the points {_tup(a['p'])} "
                f"and {_tup(a['q'])} with three decimals. math.dist does it.")
    if w == "squared":
        return (f"Print the squared distance between {_tup(a['p'])} and {_tup(a['q'])}: the sum of "
                f"the squared differences, one coordinate at a time.")
    if w == "manhattan":
        return (f"Print the Manhattan distance between {_tup(a['p'])} and {_tup(a['q'])}: the sum of "
                f"the absolute differences, as if walking city blocks.")
    pts = ", ".join(_tup(p) for p in a["points"])
    if w == "nearest":
        return (f"Of the points {pts}, find the one nearest to {_tup(a['query'])}. Print its index "
                f"and the point, separated by a space.")
    return (f"Sort the indexes of the points {pts} from nearest to farthest from "
            f"{_tup(a['query'])}, and print them separated by spaces.")


DISTANCE_PAGE = _page(
    "py-ml-distance", _FIRST + 1, "Machine learning: distance",
    "Many models decide by asking which examples are SIMILAR, and similar means close: treat "
    "each example's features as a point and measure the distance between points. The "
    "EUCLIDEAN distance is the straight line: the square root of the sum of squared "
    "differences, sqrt((x1 - x2)**2 + (y1 - y2)**2). math.dist(p, q) works it out for points "
    "with any number of coordinates. The SQUARED distance leaves the square root off: it is "
    "a whole number when the points are, and it puts points in the same order, so code that "
    "only compares distances often uses it. The MANHATTAN distance adds the absolute "
    "differences instead, like walking a grid of streets. To find the nearest point, work "
    "out every distance and take the smallest; to rank points, sort their indexes with the "
    "distance as the key: sorted(range(len(points)), key=lambda i: math.dist(points[i], q)).",
    "math.dist((0, 0), (3, 4)) is 5.0; the squared distance is 9 + 16 = 25; the Manhattan "
    "distance is 3 + 4 = 7",
    "py_ml_distance",
    _deal("py_ml_distance", 3731,
          ["euclid"] * 4 + ["squared"] * 4 + ["manhattan"] * 4 + ["nearest"] * 4 + ["ranked"] * 4,
          _distance_make, _distance_say),
)


# ── 374. k-nearest neighbours ────────────────────────────────

_PAIRS = [("cat", "dog"), ("red", "blue"), ("spam", "ham"), ("apple", "pear")]


def _knn_make(rng, want):
    a, b = rng.choice(_PAIRS)
    data = []
    for _ in range(rng.randint(6, 8)):
        label = rng.choice([a, b])
        cx = 2 if label == a else 7
        data.append([cx + rng.randint(-2, 2), cx + rng.randint(-2, 2), label])
    k = rng.choice([3, 3, 5]) if want != "neighbours" else rng.choice([2, 3, 4])
    if want == "predict_many":
        return {"data": data, "k": rng.choice([1, 3]), "queries": [_point(rng) for _ in range(3)]}
    return {"data": data, "k": k, "query": _point(rng)}


def _knn_say(a):
    w = a["want"]
    data = ", ".join(repr(tuple(r)) for r in a["data"])
    lead = (f"Each of these labelled examples is (x, y, label): {data}. Use the squared distance "
            f"to compare closeness.")
    if w == "predict":
        return (f"{lead} Predict the label of the point {_tup(a['query'])} with k = {a['k']}: take "
                f"the {a['k']} nearest examples and print the label most of them have.")
    if w == "neighbours":
        return (f"{lead} Print the labels of the {a['k']} examples nearest to {_tup(a['query'])}, "
                f"nearest first, separated by spaces.")
    if w == "votes":
        return (f"{lead} Take the {a['k']} examples nearest to {_tup(a['query'])} and print how "
                f"many of them have each label: one label and its count per line, labels in "
                f"alphabetical order.")
    qs = ", ".join(_tup(q) for q in a["queries"])
    return (f"{lead} With k = {a['k']}, predict a label for each of the points {qs}. Print each "
            f"point and its predicted label on a line, separated by a space.")


KNN_PAGE = _page(
    "py-ml-knn", _FIRST + 2, "Machine learning: k-nearest neighbours",
    "k-nearest neighbours (k-NN) is the simplest classifier there is, and it does not train "
    "at all: it keeps every labelled example, and to label a new point it finds the k "
    "examples nearest to it and lets them VOTE. The label most of them carry wins. "
    "In Python: sort the examples by their distance to the new point, "
    "near = sorted(data, key=lambda p: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2), take the "
    "labels of the first k, labels = [p[2] for p in near[:k]], and pick the commonest, "
    "max(set(labels), key=labels.count). k is a choice you make: k = 1 copies the single "
    "nearest example and is thrown off by one odd point; a bigger k smooths that out but can "
    "drown a small group. An odd k avoids a tied vote between two labels.",
    "with examples (1, 1, 'cat'), (2, 1, 'cat'), (8, 8, 'dog') and k = 3, the point (2, 2) "
    "has neighbours cat, cat, dog, so the prediction is cat",
    "py_ml_knn",
    _deal("py_ml_knn", 3741,
          ["predict"] * 7 + ["neighbours"] * 5 + ["votes"] * 4 + ["predict_many"] * 4,
          _knn_make, _knn_say),
)


# ── 375. Training and test data ──────────────────────────────

def _split_make(rng, want):
    if want == "split":
        return {"rows": list(range(1, rng.randint(8, 12) + 1)), "n": rng.choice([3, 4, 5])}
    if want == "fold":
        k = rng.choice([3, 4])
        return {"rows": [rng.randint(10, 99) for _ in range(rng.randint(7, 10))], "k": k,
                "i": rng.randint(0, k - 1)}
    a, b = rng.choice(_PAIRS)
    labels = [rng.choice([a, b]) for _ in range(rng.choice([4, 5, 8, 10]))]
    if want == "baseline":
        return {"train": [rng.choice([a, a, b]) for _ in range(7)], "labels": labels}
    preds = [x if rng.random() < 0.7 else (b if x == a else a) for x in labels]
    return {"labels": labels, "preds": preds}


def _split_say(a):
    w = a["want"]
    if w == "split":
        return (f"Split the rows {a['rows']} into a test set and a training set: every "
                f"{a['n']}th row, starting with the first (rows[::{a['n']}]), is for testing and "
                f"the rest are for training. Print the size of the training set and of the test "
                f"set on one line, then the test set.")
    if w == "fold":
        return (f"Cross-validation splits the rows {a['rows']} into k = {a['k']} folds: fold i "
                f"is every row whose index j has j % k == i. For fold i = {a['i']}, print the "
                f"test rows (that fold) on one line and the training rows (all the others) on "
                f"the next.")
    if w == "baseline":
        return (f"A baseline model ignores the input and always guesses the commonest label of "
                f"the training data {a['train']}. Print that label, then its accuracy on the test "
                f"labels {a['labels']} as a percentage with one decimal and a % sign, separated "
                f"by a space.")
    if w == "accuracy":
        return (f"A model predicted {a['preds']} for examples whose true labels are "
                f"{a['labels']}. Print its accuracy, the share it got right, as a percentage with "
                f"one decimal followed by a % sign.")
    return (f"A model predicted {a['preds']} for examples whose true labels are {a['labels']}. "
            f"Print the list of the indexes it got wrong.")


SPLIT_PAGE = _page(
    "py-ml-split", _FIRST + 3, "Machine learning: training and test data",
    "A model is only worth something if it works on data it has NOT seen. So before training, "
    "set some examples aside: the model learns from the TRAINING set and is scored on the TEST "
    "set. Scoring it on its own training data would be like marking an exam the student had "
    "the answers to. Real code shuffles before splitting; here the split is fixed so the "
    "answers are too: rows[::3] takes every third row for testing. CROSS-VALIDATION repeats "
    "that k times with a different slice held out each time (fold i is rows[i::k]), so every "
    "row gets tested once. ACCURACY is the share of predictions that are right. Always "
    "compare it with a BASELINE, the score of a model that just guesses the commonest label: "
    "90% accuracy is nothing special if 90% of the examples have the same label.",
    "rows = [1, 2, 3, 4, 5, 6]; rows[::3] is [1, 4]; labels ['a', 'b', 'a'] against "
    "predictions ['a', 'a', 'a'] are 2 right of 3, which prints as 66.7%",
    "py_ml_split",
    _deal("py_ml_split", 3751,
          ["split"] * 4 + ["fold"] * 4 + ["accuracy"] * 4 + ["baseline"] * 4 + ["wrong"] * 4,
          _split_make, _split_say),
)


# ── 376. The confusion matrix ────────────────────────────────

def _metrics_make(rng, want):
    n = rng.randint(8, 12)
    actual = [rng.randint(0, 1) for _ in range(n)]
    predicted = [x if rng.random() < 0.7 else 1 - x for x in actual]
    return {"actual": actual, "predicted": predicted}


def _metrics_say(a):
    lead = (f"A spam filter marked emails {a['predicted']} (1 = spam) and the truth is "
            f"{a['actual']}.")
    w = a["want"]
    if w == "counts":
        return (f"{lead} Print the true positives, false positives, false negatives and true "
                f"negatives, in that order, separated by spaces.")
    if w == "accuracy":
        return f"{lead} Print the accuracy, the share it got right, as a number with two decimals."
    if w == "precision":
        return (f"{lead} Print its precision with two decimals: of the emails it marked as spam, "
                f"the share that really were.")
    if w == "recall":
        return (f"{lead} Print its recall with two decimals: of the emails that really were spam, "
                f"the share it caught.")
    return (f"{lead} Print its F1 score with two decimals: 2 * precision * recall / (precision + "
            f"recall).")


METRICS_PAGE = _page(
    "py-ml-metrics", _FIRST + 4, "Machine learning: the confusion matrix",
    "Accuracy hides which mistakes a model makes, and for a yes/no question the two kinds "
    "are not equally bad. Call 1 the POSITIVE class (spam, sick, fraud). Every prediction "
    "lands in one of four boxes: a TRUE POSITIVE (said 1, was 1), a FALSE POSITIVE (said 1, "
    "was 0: a good email in the spam folder), a FALSE NEGATIVE (said 0, was 1: spam that got "
    "through) and a TRUE NEGATIVE. The four counts are the CONFUSION MATRIX. PRECISION = "
    "tp / (tp + fp) answers 'when it says spam, how often is it right?'; RECALL = tp / (tp + "
    "fn) answers 'of all the spam, how much did it catch?'. Raising one usually lowers the "
    "other. The F1 SCORE, 2 * p * r / (p + r), is one number that is only high when both are. "
    "Count a box by walking the two lists together: sum(1 for a, p in zip(actual, predicted) "
    "if a == 1 and p == 1).",
    "actual [1, 0, 1, 1], predicted [1, 1, 0, 1]: tp 2, fp 1, fn 1, tn 0; precision 2 / 3 "
    "prints as 0.67 and recall 2 / 3 as 0.67",
    "py_ml_metrics",
    _deal("py_ml_metrics", 3761,
          ["counts"] * 4 + ["accuracy"] * 3 + ["precision"] * 5 + ["recall"] * 4 + ["f1"] * 4,
          _metrics_make, _metrics_say),
)


# ── 377. A linear model ──────────────────────────────────────

def _linear_make(rng, want):
    n = rng.randint(4, 6)
    w, b = rng.randint(1, 5), rng.randint(-3, 6)
    xs = sorted(rng.sample(range(0, 10), n))
    ys = [w * x + b + rng.randint(-3, 3) for x in xs]
    if want == "better":
        return {"xs": xs, "ys": ys, "m1": [w, b + rng.randint(-2, 2)],
                "m2": [w + rng.choice([-1, 1]), b + rng.randint(-3, 3)]}
    return {"xs": xs, "ys": ys, "w": w, "b": b}


def _line(w, b) -> str:
    """y = w * x + b, written the way a person would: '- 2', not '+ -2'."""
    if b == 0:
        return f"y = {w} * x"
    return f"y = {w} * x {'-' if b < 0 else '+'} {abs(b)}"


def _linear_say(a):
    lead = f"The data is xs = {a['xs']} and ys = {a['ys']}."
    w = a["want"]
    if w == "better":
        (w1, b1), (w2, b2) = a["m1"], a["m2"]
        return (f"{lead} Two models are on offer: {_line(w1, b1)} (first) and {_line(w2, b2)} "
                f"(second). Print the word first or second for the one with the lower "
                f"mean squared error.")
    model = f"The model is {_line(a['w'], a['b'])}."
    if w == "predict":
        return f"{lead} {model} Print its predictions for xs, separated by spaces."
    if w == "residuals":
        return (f"{lead} {model} Print the list of its residuals, actual minus predicted, one "
                f"for each x.")
    if w == "mse":
        return (f"{lead} {model} Print its mean squared error with two decimals: the mean of "
                f"(predicted - actual) squared.")
    return (f"{lead} {model} Print its mean absolute error with two decimals: the mean of the "
            f"absolute differences.")


LINEAR_PAGE = _page(
    "py-ml-linear", _FIRST + 5, "Machine learning: a linear model and its error",
    "A MODEL is a function from features to a prediction, with numbers inside it that can be "
    "tuned. The simplest is a straight line, y = w * x + b: w (the WEIGHT, or slope) says how "
    "much y changes for each step in x, and b (the BIAS, or intercept) is where the line "
    "crosses x = 0. To know how good a model is, compare its predictions with the true values. "
    "A RESIDUAL is actual minus predicted for one example. The MEAN SQUARED ERROR (MSE) "
    "averages the squared residuals: squaring makes every error count as positive and makes "
    "big misses count much more than small ones. The MEAN ABSOLUTE ERROR averages the plain "
    "sizes of the misses instead. 'Training' a model means searching for the w and b with the "
    "lowest error, which is what the next two pages do.",
    "for y = 2 * x + 1 and the point x = 3, y = 8: the prediction is 7, the residual 1 and "
    "the squared error 1",
    "py_ml_linear",
    _deal("py_ml_linear", 3771,
          ["predict"] * 4 + ["residuals"] * 4 + ["mse"] * 5 + ["mae"] * 3 + ["better"] * 4,
          _linear_make, _linear_say),
)


# ── 378. Fitting a line ──────────────────────────────────────

def _fit_make(rng, want):
    n = rng.randint(4, 6)
    w, b = rng.randint(1, 4), rng.randint(0, 6)
    xs = sorted(rng.sample(range(1, 12), n))
    ys = [w * x + b + rng.randint(-2, 2) for x in xs]
    return {"xs": xs, "ys": ys, "x": rng.randint(12, 20)}


def _fit_say(a):
    lead = (f"Fit a straight line to xs = {a['xs']} and ys = {a['ys']} by least squares: slope = "
            f"sum((x - mean_x) * (y - mean_y)) / sum((x - mean_x) ** 2), and intercept = mean_y "
            f"- slope * mean_x.")
    w = a["want"]
    if w == "slope":
        return f"{lead} Print the slope with three decimals."
    if w == "intercept":
        return f"{lead} Print the intercept with three decimals."
    if w == "line":
        return f"{lead} Print the line as y = SLOPE * x + INTERCEPT, both with two decimals."
    return f"{lead} Use it to predict y for x = {a['x']}, and print the prediction with two decimals."


FIT_PAGE = _page(
    "py-ml-fit", _FIRST + 6, "Machine learning: fitting a line",
    "LINEAR REGRESSION finds the line y = slope * x + intercept that fits some points best, "
    "where 'best' means the lowest mean squared error. For one input there is a formula, "
    "called LEAST SQUARES. Work out the mean of the xs and of the ys. The slope is how x and "
    "y move together divided by how much x moves on its own: sum((x - mx) * (y - my)) / "
    "sum((x - mx) ** 2). The best line always passes through the point (mx, my), which gives "
    "the intercept: my - slope * mx. Then a prediction for a new x is slope * x + intercept. "
    "Most models have no formula like this, which is why the next page finds w and b by "
    "taking small steps instead.",
    "xs = [1, 2, 3], ys = [2, 4, 6]: mx = 2, my = 4, slope = (2 + 0 + 2) / (1 + 0 + 1) = 2.0, "
    "intercept = 4 - 2 * 2 = 0.0",
    "py_ml_fit",
    _deal("py_ml_fit", 3781,
          ["slope"] * 5 + ["intercept"] * 5 + ["line"] * 5 + ["predict"] * 5,
          _fit_make, _fit_say),
)


# ── 379. Gradient descent ────────────────────────────────────

def _gd_make(rng, want):
    n = rng.randint(3, 4)
    xs = sorted(rng.sample(range(1, 6), n))
    w = rng.randint(1, 3)
    ys = [w * x + rng.randint(0, 2) for x in xs]
    if want == "gradient":
        return {"xs": xs, "ys": ys, "w": rng.randint(0, 3), "b": rng.randint(0, 2)}
    return {"xs": xs, "ys": ys, "lr": rng.choice(["0.01", "0.02", "0.05"]),
            "steps": rng.randint(1, 3)}


def _gd_say(a):
    lead = f"The data is xs = {a['xs']} and ys = {a['ys']}, and the model is y = w * x + b."
    rule = ("The gradient of the mean squared error is dw = 2 * mean((w * x + b - y) * x) and "
            "db = 2 * mean(w * x + b - y).")
    w = a["want"]
    if w == "gradient":
        return f"{lead} {rule} Print dw and db at w = {a['w']}, b = {a['b']}, with three decimals each."
    steps = f"{a['steps']} step" + ("s" if a["steps"] > 1 else "")
    if w == "no_bias":
        return (f"The data is xs = {a['xs']} and ys = {a['ys']}, and the model is y = w * x, with "
                f"no bias. The gradient of the mean squared error is dw = 2 * mean((w * x - y) * "
                f"x). Start at w = 0, take {steps} of gradient descent with a learning rate of "
                f"{a['lr']} (w = w - lr * dw), and print w with four decimals.")
    if w == "after":
        return (f"{lead} {rule} Start at w = 0 and b = 0, take {steps} of gradient descent with a "
                f"learning rate of {a['lr']} (w = w - lr * dw, b = b - lr * db, both from the same "
                f"gradient), and print w and b with four decimals each.")
    return (f"{lead} {rule} Start at w = 0 and b = 0 and take {steps} of gradient descent with a "
            f"learning rate of {a['lr']}. Before each step, print the mean squared error with "
            f"three decimals, one to a line.")


GD_PAGE = _page(
    "py-ml-gd", _FIRST + 7, "Machine learning: gradient descent",
    "GRADIENT DESCENT is how nearly every model is trained, neural networks included. Picture "
    "the error as a valley and the weights as where you stand: the GRADIENT says which way is "
    "uphill and how steep, so take a small step the other way and repeat. For y = w * x + b "
    "and mean squared error, the gradient is dw = 2 * mean(error * x) and db = 2 * "
    "mean(error), where error = w * x + b - y for each example. One STEP is w = w - lr * dw "
    "and b = b - lr * db, both worked out from the same errors before either changes. The "
    "LEARNING RATE lr sets the size of a step: too small and it crawls, too big and it jumps "
    "over the bottom of the valley and the error grows. Watch the error after each step: it "
    "should fall.",
    "xs = [1, 2], ys = [2, 4], w = b = 0: the errors are -2 and -4, so dw = 2 * (-2 - 8) / 2 "
    "= -10 and db = 2 * (-6) / 2 = -6; one step with lr = 0.1 gives w = 1.0, b = 0.6",
    "py_ml_gd",
    _deal("py_ml_gd", 3791,
          ["gradient"] * 4 + ["after"] * 6 + ["losses"] * 5 + ["no_bias"] * 5,
          _gd_make, _gd_say),
)


# ── 380. A perceptron ────────────────────────────────────────

_GATES = {
    "AND": [((0, 0), 0), ((0, 1), 0), ((1, 0), 0), ((1, 1), 1)],
    "OR": [((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 1)],
}


def _perceptron_make(rng, want):
    if want == "output":
        # Dealt until some inputs fire and some do not: all zeros teaches nothing.
        while True:
            w, b = [rng.randint(-3, 3), rng.randint(-3, 3)], rng.randint(-3, 2)
            xs = [list(divmod(i, 4)) for i in sorted(rng.sample(range(16), 3))]
            fired = {1 if w[0] * x[0] + w[1] * x[1] + b > 0 else 0 for x in xs}
            if fired == {0, 1}:
                return {"w": w, "b": b, "inputs": xs}
    gate = rng.choice(list(_GATES))
    if rng.random() < 0.5:
        data = [[list(x), t] for x, t in _GATES[gate]]
    else:
        data = []
        for _ in range(rng.randint(4, 5)):
            x = [rng.randint(-3, 3), rng.randint(-3, 3)]
            data.append([x, 1 if x[0] + x[1] > 0 else 0])
    return {"data": data, "epochs": rng.randint(1, 4)}


def _perceptron_say(a):
    rule = ("A perceptron outputs 1 if sum(w[i] * x[i]) + b > 0, else 0.")
    w = a["want"]
    if w == "output":
        xs = ", ".join(_tup(x) for x in a["inputs"])
        return (f"{rule} With weights {a['w']} and bias {a['b']}, print each of the inputs {xs} "
                f"and the perceptron's output on a line, separated by a space.")
    data = ", ".join(f"({_tup(x)}, {t})" for x, t in a["data"])
    learn = (f"Train it on the examples {data}, each (inputs, target), starting from all-zero "
             f"weights and a bias of 0. For each example in turn: err = target - output, then "
             f"add err * x[i] to each weight and err to the bias.")
    ep = f"{a['epochs']} epoch" + ("s" if a["epochs"] > 1 else "")
    if w == "train":
        return f"{rule} {learn} After {ep} (passes over the data), print the weights list and the bias."
    return (f"{rule} {learn} Run {ep} (passes over the data) and print, for each one, how many "
            f"examples it got wrong (err not 0), one to a line.")


PERCEPTRON_PAGE = _page(
    "py-ml-perceptron", _FIRST + 8, "Machine learning: a perceptron",
    "The PERCEPTRON (1958) is the ancestor of the neural network, and one artificial neuron "
    "still works the same way: multiply each input by a WEIGHT, add them up with a BIAS, and "
    "'fire' (output 1) if the total is above 0. Its LEARNING RULE is just as small: show it "
    "an example, and if its answer is wrong, nudge each weight by err * input, where err = "
    "target - output (+1 if it should have fired, -1 if it should not), and nudge the bias by "
    "err. A right answer changes nothing. One pass over all the examples is an EPOCH. If a "
    "straight line can separate the 1s from the 0s (as for AND and OR), repeated epochs are "
    "guaranteed to reach zero mistakes. XOR cannot be separated by one line, which is why "
    "networks stack many neurons in layers.",
    "w = [1, 1], b = -1: the input (1, 1) gives 1 + 1 - 1 = 1 > 0, so 1; (1, 0) gives 0, "
    "which is not above 0, so 0. That is AND.",
    "py_ml_perceptron",
    _deal("py_ml_perceptron", 3801,
          ["output"] * 6 + ["train"] * 7 + ["mistakes"] * 7,
          _perceptron_make, _perceptron_say),
)


# ── 381. k-means ─────────────────────────────────────────────

def _kmeans_make(rng, want):
    k = 2 if rng.random() < 0.6 else 3
    centres = sorted(rng.sample(range(0, 40), k))
    pts = sorted(c + rng.randint(-4, 4) for c in centres for _ in range(rng.randint(2, 3)))
    # Starting guesses among the points' own range, so the clusters have
    # something to find (a guess far outside them all is a lesson once, in
    # the converge rows, not twenty times).
    starts = sorted(rng.sample(range(min(pts), max(pts) + 1), k))
    return {"points": pts, "centroids": starts}


def _kmeans_say(a):
    lead = (f"Cluster the numbers {a['points']} with k-means, starting from the centroids "
            f"{a['centroids']}. Each point belongs to its nearest centroid (cluster 0 is the "
            f"first centroid).")
    w = a["want"]
    if w == "assign":
        return f"{lead} Print the list of the cluster each point is assigned to."
    if w == "sizes":
        return f"{lead} Print how many points each cluster gets, in cluster order, separated by spaces."
    if w == "update":
        return (f"{lead} Assign the points once, move each centroid to the mean of its points, "
                f"and print the new centroids with two decimals, separated by spaces.")
    return (f"{lead} Repeat assigning and updating until the centroids stop moving. Print the "
            f"number of updates that moved them, then the final centroids with two decimals, all "
            f"separated by spaces.")


KMEANS_PAGE = _page(
    "py-ml-kmeans", _FIRST + 9, "Machine learning: k-means clustering",
    "Everything so far was SUPERVISED learning: every example came with the right answer. "
    "CLUSTERING is UNSUPERVISED: there are no labels, and the job is to find groups. K-MEANS "
    "does it with two steps on repeat. Start with k guesses for the group centres "
    "(CENTROIDS). ASSIGN: each point joins the cluster of its nearest centroid. UPDATE: each "
    "centroid moves to the mean of the points that joined it. Repeat until the centroids stop "
    "moving. It always settles, but where it settles depends on the starting guesses, which "
    "is why real code tries several starts. Here the points are single numbers so the "
    "distance is abs(p - c); with more features it would be math.dist. To find a point's "
    "nearest centroid: min(range(len(centroids)), key=lambda j: abs(p - centroids[j])).",
    "points [1, 2, 9, 10], centroids [0.0, 5.0]: assign gives [0, 0, 1, 1]; update moves the "
    "centroids to 1.5 and 9.5; assigning again changes nothing, so it has settled",
    "py_ml_kmeans",
    _deal("py_ml_kmeans", 3811,
          ["assign"] * 5 + ["sizes"] * 4 + ["update"] * 6 + ["converge"] * 5,
          _kmeans_make, _kmeans_say),
)


PYML_PAGES: tuple[Page, ...] = (
    FEATURES_PAGE,
    DISTANCE_PAGE,
    KNN_PAGE,
    SPLIT_PAGE,
    METRICS_PAGE,
    LINEAR_PAGE,
    FIT_PAGE,
    GD_PAGE,
    PERCEPTRON_PAGE,
    KMEANS_PAGE,
)
