"""Rust from zero: the first programs, then ownership and borrowing - what makes Rust Rust."""

from code_coach.quests import Quest, brain, chapter, concepts, wb

ORDER = 52

QUEST = Quest(
    id="rust",
    title="Rust from zero",
    goal="Write small Rust programs, and explain a move, a borrow and why the borrow checker said no.",
    blurb="The same first programs as every language, then lists, functions and strings, a second round of each "
          "idea, then ownership: Option, iterators, maps, clone, Rc and RefCell - with the drills that make the "
          "borrow checker predictable.",
    after="Next: Systems and hardware, and Rust's history in Concepts.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "println!, arithmetic, let and let mut, loops and if.",
            wb("rust", "1-25"),
            brain("rust", "rs_eval"),
        ),
        chapter(
            "Building up: vectors, functions, strings",
            "Vec, functions that return a value, String and &str, match.",
            wb("rust", "26-56"),
            brain("rust", "rs_string", "rs_match", "rs_struct"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met.",
            wb("rust", "57-80"),
            concepts("rust", "data-structures-big-o"),
        ),
        chapter(
            "Ownership and the standard library",
            "Moves and borrows, Option, iterators and collect, HashMap's entry, clone, Rc and RefCell.",
            wb("rust", "81-94"),
            brain("rust", "rs_own", "rs_borrow", "rs_iter", "rs_collect"),
            concepts("rust", "rust-semantics", "managed-memory", "history-rust"),
        ),
    ),
)
