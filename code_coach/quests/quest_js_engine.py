"""JavaScript under the hood: scope, this, prototypes, values, the event loop and Node, as interviewers ask them."""

from code_coach.quests import Quest, chapter, concepts, of, wb

ORDER = 126

QUEST = Quest(
    id="js-engine",
    title="JavaScript under the hood",
    goal="Explain what JavaScript is doing - scope, this, prototypes, the event loop - well enough for an interview.",
    blurb="The interview questions on each idea, then the Workbook pages that make you write it: closures and "
          "this, objects and arrays, promises and timers, and Node's own modules.",
    after="Next: the Concepts tab's other topics, or Tickets for a JavaScript codebase.",
    chapters=(
        chapter(
            "Scope, this and prototypes",
            "Hoisting, closures, how this is decided, call/apply/bind, and the prototype chain behind class.",
            concepts("javascript", "javascript-semantics", "js-closures-scope", "js-this-binding",
                     "js-prototypes-classes"),
            wb("javascript", "110", "121-122", "127", "143-144", "149", "151", "158"),
            of("errors", "err-js-var-function-early", "err-jsg-this-in-timer", "err-jsg-method-as-callback"),
        ),
        chapter(
            "Objects, arrays and values",
            "Spread and structuredClone, freeze and seal, Maps, Sets, BigInt, the number checks and sorting objects.",
            concepts("javascript", "js-objects-arrays-immutability"),
            wb("javascript", "106-109", "111-120", "123-126", "128-134", "137-138", "141-142", "145-148", "150",
               "152-157", "159-165"),
        ),
        chapter(
            "The event loop",
            "Microtasks before timers, what a Promise runs straight away, async/await and running things in parallel.",
            concepts("javascript", "js-event-loop-timers", "js-promises-async"),
            wb("javascript", "135-136", "139-140", "208-217"),
            of("predict", "predict-jsa-timeout-zero", "predict-jsa-executor-is-sync", "predict-jsa-timer-delays"),
        ),
        chapter(
            "Node",
            "Paths, arguments, files, JSON, events and the environment - and how JavaScript projects are tested.",
            concepts("javascript", "node-internals", "web-testing-tooling"),
            wb("javascript", "238-245"),
            of("predict", "predict-jsnd-argv-indexes", "predict-jsnd-join-vs-resolve"),
        ),
    ),
)
