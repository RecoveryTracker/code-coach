"""When game code breaks: the error messages a JavaScript game program runs into, and the numbers it gets wrong."""

from code_coach.quests import Quest, chapter, of

ORDER = 138

QUEST = Quest(
    id="game-errors",
    title="When game code breaks",
    goal="Read the error a game loop throws and say which line, and why, before touching the code.",
    blurb="The game-shaped errors on the Errors tab: grids read one row too far, players used before they exist, "
          "enemies removed mid-loop, a flood fill that never stops. Then the off-by-ones that throw nothing at all.",
    after="Next: Canvas - write the game, and meet these for real.",
    chapters=(
        chapter(
            "Grids and maps",
            "One row past the map, a tile below the grid, a flood fill with no memory of where it has been.",
            of("errors", "err-jsg-row-past-the-map", "err-jsg-grid-out-of-bounds", "err-jsg-flood-fill-forever"),
        ),
        chapter(
            "Things that are not there yet",
            "The player before it is made, a browser loop outside a browser, mapping over a Set, a length below zero.",
            of("errors", "err-jsg-player-not-made-yet", "err-jsg-no-animation-frame", "err-jsg-set-has-no-map",
               "err-js-invalid-array-length"),
        ),
        chapter(
            "Loops that change what they count",
            "Removing enemies while counting them, and the off-by-ones that print a wrong number instead of failing.",
            of("errors", "err-jsg-splice-counted-length"),
            of("predict", "predict-jsg-ticks-inclusive", "predict-jsg-clamp-order", "predict-jspl-missing-jupiter",
               "predict-jspl-const-array"),
        ),
    ),
)
