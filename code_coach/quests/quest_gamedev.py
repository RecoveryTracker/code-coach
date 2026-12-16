"""Game programming: the maths of moving things, building a game loop, and finding game bugs - in JavaScript."""

from code_coach.quests import Quest, chapter, concepts, of, wb

ORDER = 114

QUEST = Quest(
    id="gamedev",
    title="Game programming",
    goal="Build a small game from an empty file: a loop, input, movement, collisions and states.",
    blurb="Clamp, lerp, distance, collisions and frame time first, then the parts of a game (state, loop, "
          "input, entities, tiles, random), then the bugs every game has - each with the quick puzzles that make "
          "them obvious.",
    after="Next: the Canvas tracks (Dodge, Bricks, Snake, Platformer...), where you build whole games a step at a "
          "time.",
    chapters=(
        chapter(
            "Game maths",
            "Clamp, lerp, distance, boxes and circles colliding, velocity, wrapping, grids, angles and frames.",
            wb("javascript", "188-197"),
            of("predict", "predict-jsg-negative-modulo", "predict-jsg-forgot-dt", "predict-jsg-aabb-touching",
               "predict-jsg-float-equals", "predict-jsg-tile-from-pixel"),
            of("magnets", "magnet-jsg-clamp-health", "magnet-jsg-velocity-dt", "magnet-jsg-aabb", "magnet-jsg-wrap"),
        ),
        chapter(
            "Building a game",
            "State, the loop, input, a state machine, entities, spawning, tiles and seeded randomness.",
            wb("javascript", "198-207"),
            of("magnets", "magnet-jsg-tick-loop", "magnet-jsg-held-keys", "magnet-jsg-state-machine",
               "magnet-jsg-entity-class", "magnet-jsg-fixed-step", "magnet-jsg-tile-map", "magnet-jsg-sprite-sheet",
               "magnet-jsg-filter-dead", "magnet-jsg-timer-loop"),
            of("predict", "predict-jsg-fixed-step", "predict-jsg-state-table", "predict-jsg-held-keys",
               "predict-jsg-sprite-frames", "predict-jsg-timer-loop"),
        ),
        chapter(
            "Finding game bugs",
            "Things that fall through walls, stick, vanish or crash - and why.",
            of("bughunt", "hunt-jsg-heal-to-zero", "hunt-jsg-fall-without-dt", "hunt-jsg-wrap-left-edge",
               "hunt-jsg-right-wall-missing", "hunt-jsg-stuck-key", "hunt-jsg-coin-not-collected",
               "hunt-jsg-rows-and-columns", "hunt-jsg-half-a-frame", "hunt-jsg-coins-vanish",
               "hunt-jsg-lift-never-stops", "hunt-jsg-bat-survives", "hunt-jsg-score-screen-crash",
               "hunt-jsg-run-stops-dead"),
            of("predict", "predict-jsg-splice-in-loop", "predict-jsg-nan-velocity", "predict-jsg-this-in-timer"),
            concepts("javascript", "js-browser-game-dev"),
        ),
    ),
)
