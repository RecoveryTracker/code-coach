"""React: read components the way React runs them, then the words an interview uses, for the web and React Native."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 113

QUEST = Quest(
    id="react",
    title="React, fast",
    goal="Read any small React component and say what it renders, what a click leaves on screen and when its "
         "effects run, then talk through React and React Native in an interview.",
    blurb="JSX and props, state and why a set does not change the variable, effects and their order, refs, "
          "re-renders and memo, keys and forms; then writing components, quick drills, ordering and debugging "
          "them, and the React and React Native interview questions. The Slides tab has three React decks under "
          "JavaScript to watch first, and the quiz has a React deck.",
    after="Next: Front-end web, and TypeScript from zero.",
    chapters=(
        chapter(
            "JSX and props",
            "What a component puts in the page: fragments, braces, the 0 trap, escaping, props and children.",
            of("react", "jsx-fragment", "jsx-classname", "jsx-zero", "jsx-nothing", "jsx-array", "jsx-escape",
               "jsx-style", "jsx-lowercase", "props-default", "props-children", "props-string", "props-bare",
               "props-spread"),
        ),
        chapter(
            "State",
            "Setters, batching, updater functions, replacing objects and arrays, and where state lives.",
            of("react", "state-three-sets", "state-updater", "state-stale-log", "state-mixed", "state-mixed-2",
               "state-object", "state-mutate", "state-key-reset", "state-same-spot"),
        ),
        chapter(
            "Effects, refs and re-renders",
            "When effects run and clean up, StrictMode, refs, and which components render again.",
            of("react", "eff-order", "eff-every-render", "eff-cleanup", "eff-empty-list", "eff-strict", "eff-layout",
               "ref-count", "rr-child", "rr-memo", "rr-memo-object", "rr-memo-callback"),
        ),
        chapter(
            "Lists and forms",
            "Keys and the index trap, controlled and uncontrolled inputs.",
            of("react", "list-map", "list-index-key", "list-id-key", "form-controlled", "form-no-onchange"),
        ),
        chapter(
            "Write components",
            "The Workbook's React pages: render, props, lists, conditions, children, a table, state and effects.",
            wb("javascript", "268-277"),
        ),
        chapter(
            "Quick drills",
            "Brain Drills in JavaScript: what shows, what is logged, what renders again, what React refuses.",
            brain("javascript", "rx_show", "rx_logs", "rx_again", "rx_error"),
        ),
        chapter(
            "Predict the logs",
            "Read a component and say what it logs: renders, batching, updaters, effects and memo.",
            of("predict", "predict-react-and-zero", "predict-react-set-renders", "predict-react-three-sets",
               "predict-react-updaters", "predict-react-same-value", "predict-react-effect-order",
               "predict-react-cleanup", "predict-react-memo", "predict-react-ref", "predict-react-strict"),
        ),
        chapter(
            "Order it and debug it",
            "Put a component's lines back in order, read React's error messages, and hunt a bug from its report.",
            of("magnets", "magnet-react-greeting", "magnet-react-list", "magnet-react-early-return",
               "magnet-react-render-order", "magnet-react-state-update", "magnet-react-cleanup",
               "magnet-react-custom-hook"),
            of("errors", "err-react-missing-prop", "err-react-ref-in-render", "err-react-null-state",
               "err-react-object-map", "err-react-no-provider"),
            of("bughunt", "hunt-react-zero-count", "hunt-react-default-null", "hunt-react-sort-props",
               "hunt-react-stale-updates", "hunt-react-push-state", "hunt-react-index-keys"),
        ),
        chapter(
            "Say it in an interview",
            "React's ideas in words, and React Native: native views, Flexbox, lists, the New Architecture, Expo.",
            concepts("javascript", "react", "react-native"),
        ),
    ),
)
