"""Machine learning foundations: data handling in plain Python, then the models built by hand."""

from code_coach.quests import Quest, brain, chapter, concepts, wb

ORDER = 105

QUEST = Quest(
    id="ml",
    title="Machine learning foundations",
    goal="Build the classic models by hand - nearest neighbours, a line, a perceptron, k-means - and judge them "
         "honestly.",
    blurb="No libraries doing the work for you: first the data skills (counting, grouping, records, statistics), "
          "then features, distance and the first models, then fitting with gradient descent and finding "
          "clusters - with the questions an ML interview asks about training and evaluation.",
    after="Next: Data analysis and Quant foundations, then a real library (scikit-learn) on a small dataset of "
          "your own.",
    chapters=(
        chapter(
            "Groundwork: data in plain Python",
            "Count, group, read records and summarise them - what every model starts from.",
            wb("python", "362-371", "statistics-use", "random-seed", "math-basics"),
            brain("python", "col_minmax", "col_sort", "number"),
        ),
        chapter(
            "First models: features, distance, neighbours, lines",
            "Turn things into numbers, measure how alike two are, predict from neighbours, split and score.",
            wb("python", "372-377"),
            concepts("python", "ml-basics"),
        ),
        chapter(
            "Learning: fitting, gradient descent, clusters",
            "Fit a line by stepping downhill, train a perceptron, and group points with k-means.",
            wb("python", "378-381"),
            concepts("python", "ml-evaluation", "probability", "py-data-numerics"),
        ),
    ),
)
