"""JavaScript projects: the Workbook's themed JavaScript pages - training numbers, music and the kitchen."""

from code_coach.quests import Quest, chapter, of, wb

ORDER = 132

QUEST = Quest(
    id="js-projects",
    title="JavaScript projects: training, music and cooking",
    goal="Use plain JavaScript on numbers from real hobbies: lifting, music and recipes.",
    blurb="Three ten-page projects from the JavaScript book. Each one turns a hobby's arithmetic into small "
          "functions: weights and plates, tempo and notes, recipes and timings. Then the traps each one hides.",
    after="Next: Canvas - the same JavaScript, drawing and moving on a page.",
    chapters=(
        chapter(
            "In the gym",
            "Training volume, macros, rest timers, one-rep maxes, percentages, overload, records, splits and plates.",
            wb("javascript", "228-237"),
            of("predict", "predict-jsbb-rest-clock", "predict-jsbb-plate-label", "predict-jsbb-sets-of-eight"),
        ),
        chapter(
            "In the studio",
            "Tempo, MIDI numbers and frequencies, transposing, scales, decibels, samples, step patterns, swing.",
            wb("javascript", "248-257"),
            of("predict", "predict-jsms-transpose-negative", "predict-jsms-beat-times", "predict-jsms-bpm-text"),
        ),
        chapter(
            "In the kitchen",
            "Scaling a recipe, units, oven temperatures, cooking times, shopping lists, cost, nutrition, a timeline.",
            wb("javascript", "258-267"),
            of("predict", "predict-jsck-tofixed-string", "predict-jsck-round-half", "predict-jsck-scaling-division"),
        ),
    ),
)
