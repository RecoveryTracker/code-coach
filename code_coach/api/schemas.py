"""Request/response models for the Code Coach API."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Mode = Literal["progressive", "skill", "random", "reps"]
CoachStyle = Literal["dictation", "vocabulary"]


class CheckItem(BaseModel):
    id: str | None = None
    label: str
    passed: bool


class SupportLinkInfo(BaseModel):
    skill_id: str
    label: str
    lesson_title: str = "Foundations · Lesson 1"


class ProblemBriefInfo(BaseModel):
    """The question behind the line you're typing, restated in our words."""

    number: int
    title: str
    difficulty: str
    statement: str
    examples: list[str] = []
    note: str = ""
    idea: str = ""
    complexity: str = ""
    url: str = ""
    # Full reference solution, for "show answer" / "check my work".
    solution: str = ""


class WorkedStageInfo(BaseModel):
    """One move in a lesson, and the code as it stands after it."""

    explain: str
    code: str = ""


class WorkedInfo(BaseModel):
    """One problem taken from the question to a finished solution."""

    problem: int
    naive: str
    why_not: str
    insight: str
    stages: list[WorkedStageInfo] = []


class PatternLessonInfo(BaseModel):
    """The reading that makes a pattern's problems make sense."""

    id: str
    name: str
    summary: str
    when: str
    template: str
    steps: list[str] = []
    pitfalls: list[str] = []
    # The lesson proper. It has to be declared here or pydantic drops it on
    # the way out, which is exactly what it did the first time.
    worked: WorkedInfo | None = None


class StudyInfo(BaseModel):
    problem: ProblemBriefInfo | None = None
    lesson: PatternLessonInfo | None = None


class WaypointInfo(BaseModel):
    id: str
    label: str
    tip: str | None = None
    keyboard_tip: str | None = None
    hint_lines: list[str] = []
    supports: list[SupportLinkInfo] = []
    kind: str = "dictation"  # dictation | build
    # Present only for LeetCode exercises — powers the Study panel.
    study: StudyInfo | None = None


class ChatRequest(BaseModel):
    message: str = ""


class ChatResponse(BaseModel):
    reply: str


class ExplainRequest(BaseModel):
    code: str = ""
    # Read the code as this language rather than the one being worked in.
    # Blank (or an id nobody knows) means the saved one, which is right
    # everywhere except a screen showing a snippet in a language of its own,
    # like a Brain Drills question in a language the app isn't set to.
    language: str = ""
    # What the code is for, when a screen knows: a Brain Drills activity id. The glossary
    # always teaches that activity's words first. Blank for every other caller.
    context: str = ""


class ExplainLine(BaseModel):
    line: int
    depth: int = 0
    source: str = ""
    text: str


class WordRef(BaseModel):
    id: str
    term: str


class Word(BaseModel):
    """One glossary entry (code_coach/glossary): a word, what it means, its rules, a verified example."""

    id: str
    term: str
    language: str
    definition: str
    rules: list[str] = []
    example: str = ""
    example_output: str = ""
    see_also: list[WordRef] = []
    # Truthy / Falsy only: the values that count as false and as true.
    counts_false: list[str] = []
    counts_true: list[str] = []


class GlossaryResponse(BaseModel):
    words: list[Word] = []


class ExplainResponse(BaseModel):
    ok: bool = True
    summary: str
    lines: list[ExplainLine] = []
    output_notes: list[str] = []
    error_note: str | None = None
    # The vocabulary the code uses, with definitions and rules (see code_coach/glossary).
    words: list[Word] = []


class GotoLessonRequest(BaseModel):
    lesson_number: int | None = None
    class_id: str | None = None
    # relative step: lesson_delta ±1 or class_delta ±1
    lesson_delta: int | None = None
    class_delta: int | None = None


class ReviewRequest(BaseModel):
    skill_id: str


class CurriculumClassInfo(BaseModel):
    id: str
    name: str
    description: str
    lessons: list[dict]


class NavigateRequest(BaseModel):
    """Free navigation across class / lesson / exercise."""
    class_id: str | None = None
    lesson_number: int | None = None
    exercise_index: int | None = None  # 0-based; client mainly owns this
    class_delta: int | None = None
    lesson_delta: int | None = None
    exercise_delta: int | None = None


class HealthResponse(BaseModel):
    ok: bool
    version: str


class SkillInfo(BaseModel):
    id: str
    name: str
    description: str
    order: int
    base_difficulty: int


class LanguageInfo(BaseModel):
    id: str
    name: str
    # Monaco's syntax-highlighting id.
    monaco: str
    extension: str
    available: bool
    # Why it isn't selectable yet.
    note: str = ""
    # Which pieces exist: runner / checks / bank / tracer.
    ready: list[str] = []


class ProgressSettingsUpdate(BaseModel):
    mode: Mode | None = None
    coach_level: int | None = Field(default=None, ge=1, le=2)
    # alias accepted for older clients
    difficulty: int | None = Field(default=None, ge=1, le=5)
    selected_skills: list[str] | None = None
    # Foundations type-along difficulty: 1 single lines … 5 functions
    dictation_level: int | None = Field(default=None, ge=1, le=5)
    # Only languages marked available are accepted.
    language: str | None = None


class ReviewDueItem(BaseModel):
    skill_id: str
    name: str
    days: int


class ProgressResponse(BaseModel):
    mode: Mode
    coach_level: int
    difficulty: int  # alias of coach_level
    selected_skills: list[str]
    total_completes: int
    unique_drills_done: int
    total_drills: int
    current_drill_id: str | None
    by_skill: dict[str, Any]
    updated_at: str
    curriculum_class: str = "foundations"
    curriculum_lesson: int = 1
    review_skill: str | None = None
    dictation_level: int = 1
    language: str = "python"
    class1_lines_done: int = 0
    class1_batch: int = 0
    # Per-class endless type-along lifetime lines
    dictation_lines: dict[str, int] = {}
    # Skills practiced before but not recently (light spaced repetition)
    review_due: list[ReviewDueItem] = []
    # Per-language workbook standing: exercises right, pages started and
    # finished, against what the workbook offers in that language.
    workbook: dict[str, dict[str, int]] = {}


class PracticeSession(BaseModel):
    drill_id: str
    title: str
    skill: str
    skill_name: str
    difficulty: int
    prompt: str
    starter: str
    steps: list[WaypointInfo]
    mode: Mode
    coach_level: int
    coach_style: CoachStyle
    meter: int  # alias coach_level
    progress: ProgressResponse
    is_lesson: bool = False
    # Curriculum labels
    class_id: str = "foundations"
    class_number: int = 1
    class_name: str = "Foundations"
    lesson_number: int = 1
    lesson_role: str = "dictation"  # dictation | build | review
    is_review: bool = False
    can_go_lesson_2: bool = True
    # Catalog for nav UI
    curriculum: list[dict] = []
    exercise_count: int = 0
    # Everything this class holds, not just the current window of 8. Without
    # it the counter resets to 1/8 each window and progress looks like a loop.
    class_total: int = 0
    # How far into that total the current window starts.
    class_position: int = 0
    # Where to land when a lesson sent you here. None means "wherever you
    # left off", which is what every other way of arriving wants.
    jump_to_exercise: int | None = None
    # Which window of the endless type-along this is. The client keys its
    # saved editor buffers on it: the drill id is the same for every window of
    # a class, so without it a new window lands on the previous one's drafts
    # and overwrites the first of them.
    window: int = 0
    # Endless Foundations type-along
    endless: bool = False
    dictation_level: int = 1
    dictation_level_label: str = "Single lines"
    lines_done: int = 0
    # Language the drill is written in, so the editor highlights it correctly.
    language: str = "python"
    editor_language: str = "python"
    # "Watch it run" needs a tracer, and "Explain my code" reads the code with
    # Python's `ast`. Only Python has either. Without these the buttons are
    # offered everywhere and fail with a parse error about Python syntax.
    can_visualize: bool = True
    can_explain: bool = True


class DrillEvaluateRequest(BaseModel):
    drill_id: str
    code: str = ""
    run: bool = False
    # Which exercise the student is currently on (0-based, client-owned).
    # Focuses the coach's "type this line" message on that line, so the
    # banner never references a different line than the exercise box.
    exercise_index: int | None = None


class WorkbookCheckRequest(BaseModel):
    """One workbook exercise, and what the student typed for it."""

    page_id: str = ""
    exercise_id: str = ""
    code: str = ""
    # Shuffle (random exercises from a range of pages): the attempt is checked
    # and a pass is counted, but it does not move "the page you were on" and a
    # wrong attempt does not replace the answer you kept for that exercise.
    review: bool = False
    # The screen carries its own language picker, so it says which one rather
    # than leaving the server to guess from the store.
    language: str | None = None


class WorkbookDraftRequest(BaseModel):
    """What is in the box right now, saved without running it.

    The same fields as a check, because it is the same thing at an earlier
    moment: half-typed, not yet run, and worth keeping anyway.
    """

    page_id: str = ""
    exercise_id: str = ""
    code: str = ""
    language: str | None = None


class WorkbookCheckResponse(BaseModel):
    passed: bool = False
    # What the program printed, and what it had to print. Both go on screen
    # side by side when they differ, because "wrong" on its own teaches you
    # nothing about which part was wrong.
    stdout: str = ""
    stderr: str = ""
    expect: str = ""
    exit_code: int = 0
    # Set when the program did not run at all, as opposed to running and
    # printing the wrong thing. A compile error is a different problem from a
    # logic error and should not read as the same one.
    failed_to_run: bool = False
    # Set when the output was right but the code is not: a print of a name
    # defined nowhere, which crashes as soon as that line runs. Said in
    # words, because the output alone looks like a pass.
    problem: str = ""
    # How far through the page this leaves you.
    done_on_page: int = 0
    page_total: int = 0


class CheckAnswerRequest(BaseModel):
    """Compare the student's own attempt against a problem's real solution."""

    code: str = ""
    pattern_id: str | None = None
    problem_number: int | None = None


class CheckAnswerResponse(BaseModel):
    ok: bool = True
    matches: bool = False
    # Where the first difference is, in plain language ("" when it matches).
    note: str = ""
    solution: str = ""
    title: str = ""


class VisualizeRequest(BaseModel):
    code: str = ""
    # Appended before running. Blank means "work one out from the problem's
    # examples" — a LeetCode answer only defines a function, so without a call
    # there is nothing to watch.
    call: str = ""
    pattern_id: str | None = None
    problem_number: int | None = None
    # Which language to trace as. Blank means the one being worked in,
    # which is right everywhere except a screen showing a snippet in a
    # language of its own: the JavaScript predict puzzles would
    # otherwise be traced as Python and fail on the first line.
    language: str | None = None


class VisualizeResponse(BaseModel):
    ok: bool = True
    steps: list[dict] = []
    truncated: bool = False
    stdout: str = ""
    stderr: str = ""
    error: str | None = None
    # The call actually used, so the UI can show and let you edit it.
    call: str = ""
    # Python only: the program's variables once it stopped (a line event fires before its line runs,
    # so no step shows what the last line did). Gotchas' "Walk through it" ends on it.
    final: dict | None = None


# ── Typing trainer ──────────────────────────────────────────


class TypingModeInfo(BaseModel):
    id: str
    name: str
    description: str
    hidden: bool
    by_name: bool
    # Whether the mode reads from a text source, so the picker knows
    # to offer the theme control. Declared by the mode rather than
    # listed again in the front end, which is where it went stale
    # twice - see the field on Mode for both times.
    uses_text: bool = False


class TypingSectionInfo(BaseModel):
    id: str
    name: str
    description: str
    modes: list[TypingModeInfo]


class TypingThemeInfo(BaseModel):
    id: str
    name: str
    description: str
    # Which modes it can drive, so the picker can grey out the rest.
    has_words: bool
    has_passages: bool
    has_blocks: bool = False


class TypingShapeInfo(BaseModel):
    """One kind of line a Same Shape drill can be pinned to."""

    id: str
    # A real line that has this shape, which names the drill better
    # than any description of it would.
    example: str
    # How many real lines share it. Shown because it is the honest
    # measure of how common the shape is, which is the whole reason
    # somebody would pick one.
    count: int


class TypingShapesResponse(BaseModel):
    theme: str
    shapes: list[TypingShapeInfo]


class HintsRequest(BaseModel):
    """Code as it stands, for a reminder about anything that won't run."""

    code: str
    language: str = "python"


class HintInfo(BaseModel):
    line: int
    message: str


class HintsResponse(BaseModel):
    hints: list[HintInfo] = []


class GotoProblemRequest(BaseModel):
    """Open the type-along for one problem, from a lesson."""

    pattern_id: str
    problem_number: int


class TypingTeachLanguage(BaseModel):
    id: str
    name: str


class TypingCatalogResponse(BaseModel):
    sections: list[TypingSectionInfo]
    # Which languages Learn and Type can teach, for its own picker.
    teach_languages: list[TypingTeachLanguage] = []
    # What the words and lines are about — a separate choice from which keys
    # you're drilling.
    themes: list[TypingThemeInfo]
    # The layout, so the on-screen keyboard is drawn from the same model the
    # drills are generated from.
    keyboard: list[list[dict[str, Any]]]
    fingers: dict[str, str]
    # Spoken names for the punctuation, so a target like "!=" can be spelled
    # out as the keys it's made of.
    names: dict[str, str]


class TypingTargetInfo(BaseModel):
    text: str
    prompt: str
    shift: bool
    note: str
    finger: str


class TypingDrillResponse(BaseModel):
    id: str
    section: str
    section_name: str
    mode: str
    mode_name: str
    theme: str
    theme_name: str
    description: str
    hidden: bool
    scoring: Literal["reaction", "wpm"]
    targets: list[TypingTargetInfo]


class TypingFingerInfo(BaseModel):
    finger: str
    name: str
    hand: Literal["left", "right"]
    home: str
    keys: list[str]
    note: str


class TypingHomeKeyInfo(BaseModel):
    char: str
    finger: str
    name: str
    # The two keys with a raised bump, which is how you find home by feel.
    anchor: bool


class TypingArticle(BaseModel):
    title: str
    body: str


class TypingQuestion(BaseModel):
    question: str
    answer: str


class TypingGuideResponse(BaseModel):
    fingers: list[TypingFingerInfo]
    home_row: list[TypingHomeKeyInfo]
    tips: list[TypingArticle]
    faq: list[TypingQuestion]


class TypingLessonInfo(BaseModel):
    number: int
    title: str
    why: str
    section: str
    mode: str
    theme: str
    section_name: str
    mode_name: str
    theme_name: str
    target_wpm: int
    target_accuracy: int
    done: bool
    best_wpm: int
    best_accuracy: int
    runs: int


class TypingCourseResponse(BaseModel):
    lessons: list[TypingLessonInfo]
    total: int
    done: int
    # The lesson to carry on with. Nothing is locked — a lesson you can't
    # reach is a lesson you can't practise.
    current: int


class TypingRecordInfo(BaseModel):
    section: str
    mode: str
    section_name: str
    mode_name: str
    best_wpm: int
    best_accuracy: int
    best_reaction_ms: int
    best_streak: int
    runs: int
    total_keys: int
    last_wpm: int
    last_accuracy: int
    updated: str


class TypingRunRequest(BaseModel):
    section: str
    mode: str
    wpm: int = Field(ge=0, le=100000)
    accuracy: int = Field(ge=0, le=100)
    reaction_ms: int = Field(ge=0, le=600000)
    streak: int = Field(ge=0)
    keystrokes: int = Field(ge=0)


class TypingRunResponse(BaseModel):
    record: TypingRecordInfo
    # Which of the four numbers this run beat, so the UI can call it out.
    beat_wpm: bool
    beat_accuracy: bool
    beat_reaction: bool
    beat_streak: bool


class RequirementItem(BaseModel):
    label: str
    passed: bool


class DrillEvaluateResponse(BaseModel):
    drill_id: str
    title: str
    skill: str
    difficulty: int
    prompt: str
    code: str
    stdout: str
    stderr: str
    exit_code: int
    ran: bool
    checks: list[CheckItem]
    passed: int
    total: int
    complete: bool
    coach_level: int = 1
    coach_style: CoachStyle = "dictation"
    next_label: str | None
    next_concept: str | None = None
    next_why: str | None = None
    next_hint: str | None = None
    next_example: str | None = None
    next_suggest: str | None = None
    next_vocab: str | None = None
    accepts_own_values: bool = True
    observation: str | None = None
    guidance: str | None = None
    adapt_example: str | None = None
    tone: str | None = None
    status: str | None = None
    just_completed: bool = False
    progress: ProgressResponse | None = None
    # Build exercises: the goal's pieces with live pass/fail (✓/✗ checklist)
    requirements: list[RequirementItem] | None = None


class KataCheckRequest(BaseModel):
    """One kata, and the function the student wrote for it."""

    kata_id: str = ""
    code: str = ""


class KataCaseResult(BaseModel):
    """One call, and whether it was right.

    The arguments are carried back rather than only the verdict, because
    "seven of ten passed" is not help — which input broke it is the whole
    of the feedback.
    """

    args: list = Field(default_factory=list)
    want: Any = None
    got: Any = None
    error: str = ""
    passed: bool = False
    # The function changed what it was handed and was not meant to. Its
    # answer can be right and the case still fails, which is the whole
    # shape of the bug and needs saying rather than showing a tick.
    changed: bool = False


class KataCheckResponse(BaseModel):
    passed: bool = False
    count: int = 0
    total: int = 0
    results: list[KataCaseResult] = Field(default_factory=list)
    # Set when the file did not run at all — a syntax error, or no
    # function by that name. A different problem from failing cases, and
    # reporting it as "0 of 10" would send someone looking in the wrong
    # place.
    broke: str = ""
    stdout: str = ""
    # What the bug was, sent only once every case passes. Naming your
    # own mistake after finding it is what makes it the last time;
    # naming it beforehand is just giving the answer away.
    bug: str = ""
    # What a Change it drill's change was, sent once every case passes.
    change: str = ""
    # How many times this one has been got right, counting this go. The
    # point of the number is that it is not a tick: these are practised
    # rather than finished.
    done: int = 0


class PredictCheckRequest(BaseModel):
    """One puzzle, and what the student thinks it prints."""

    puzzle_id: str = ""
    guess: str = ""


class PredictCheckResponse(BaseModel):
    passed: bool = False
    expect: str = ""
    guess: str = ""
    done: int = 0
    # Shown either way. A wrong guess with no explanation teaches only
    # that you were wrong, and a right one with no explanation leaves
    # you unsure whether you knew it or guessed it.
    why: str = ""

class CssCheckRequest(BaseModel):
    """One quiz, and which of the offered values was picked."""

    quiz_id: str = ""
    choice: str = ""


class CssCheckResponse(BaseModel):
    passed: bool = False
    expect: str = ""
    choice: str = ""
    done: int = 0
    # Shown either way, same as the predict puzzles: being wrong with
    # no explanation teaches only that you were wrong, and being right
    # with none leaves you unsure whether you knew it.
    why: str = ""


class DrillCheckRequest(BaseModel):
    """One drill, and what was typed into the box."""

    drill_id: str = ""
    typed: str = ""


class DrillCheckResponse(BaseModel):
    passed: bool = False
    done: int = 0
    #: The first line that differs, 1-based, or 0 when they match.
    #: Whole-file diffs are for review; here you want the one place to
    #: look, because you are about to type it again.
    first_wrong_line: int = 0
    #: That line as it should be, and as it was typed.
    want_line: str = ""
    typed_line: str = ""


class MagnetCheckRequest(BaseModel):
    """One puzzle, and the lines in the order they were arranged."""

    magnet_id: str = ""
    lines: list[str] = []


class MagnetCheckResponse(BaseModel):
    passed: bool = False
    done: int = 0
    #: What the arrangement printed, and what it should print. Both are
    #: shown on a miss: the gap between them is the lesson, and hiding
    #: the output would leave "wrong" with nothing to think about.
    printed: str = ""
    expect: str = ""
    #: Set when the arrangement could not be marked at all — pieces that
    #: are not the puzzle's, or a program that would not run. Different
    #: from being wrong, and said differently.
    broke: str = ""
    #: Shown once it is right.
    why: str = ""


class ErrorCheckRequest(BaseModel):
    """One crash, the line blamed for it, and what the message means."""

    crash_id: str = ""
    line: int = 0
    meaning: str = ""


class ErrorCheckResponse(BaseModel):
    passed: bool = False
    done: int = 0
    #: The two halves, marked separately. Being told only "wrong" when
    #: one of the two was right teaches nothing about which half you
    #: cannot do yet.
    line_right: bool = False
    meaning_right: bool = False
    #: What the answers were, once answered either way.
    line: int = 0
    meaning: str = ""
    #: What to do about this error. A message you can read and not act
    #: on is half a lesson.
    fix: str = ""


class BrainClearedRequest(BaseModel):
    """A round whose misses were all retried until right (the id /api/brain/result answered)."""

    round: str = ""


class BrainResultRequest(BaseModel):
    """One finished round of a Brain Drills activity."""

    activity: str = ""
    seconds: float = 0
    errors: int = 0
    total: int = 1
    #: Set when the round is part of a Code age check: the three share it.
    checkId: str = ""
    #: "javascript", "python", "dart", "c" or "sql": code age is kept per language.
    language: str = "javascript"
    #: A shuffle round (activity "shuffle"): the activity each question came from, in order. Its code age is held
    #: to their average par and slow times.
    activities: list[str] = []


class BrainRunRequest(BaseModel):
    """Run a Brain Drills snippet for real - "Run it" for Dart, C and SQL, which have no tracer to go through
    /api/visualize."""

    code: str = ""
    #: "dart" (the default), "c" or "sql".
    language: str = "dart"


class CanvasCheckRequest(BaseModel):
    """One Canvas step, and the whole program written for it."""

    step_id: str = ""
    code: str = ""


class CanvasCheckResponse(BaseModel):
    passed: bool = False
    message: str = ""
    done: int = 0


class CanvasPageRequest(BaseModel):
    """A To-do step's page: the preview's, or the hidden one a check plays."""

    step_id: str = ""
    code: str = ""
    #: 'play' for the preview, 'check' for the page a check runs in.
    mode: Literal["play", "check"] = "play"
    #: What the preview's localStorage held when it was last loaded.
    storage: dict[str, str] = Field(default_factory=dict)


class CanvasPassedRequest(BaseModel):
    """A pass the browser saw, for a step checked in the browser."""

    step_id: str = ""


class PyCanvasStartRequest(BaseModel):
    """Run a Python Canvas step's program in a session of its own."""

    step_id: str = ""
    code: str = Field(default="", max_length=200_000)


class PyCanvasEvent(BaseModel):
    """Something that happened on the canvas since the last step."""

    type: Literal["keydown", "keyup", "click", "mousemove"]
    key: str = Field(default="", max_length=40)
    x: float = 0
    y: float = 0


class PyCanvasStepRequest(BaseModel):
    """Run `frames` more frames: the keys held, and what happened since the last step."""

    session: str = ""
    frames: int = Field(default=1, ge=1, le=120)
    #: Seconds per frame; the program's dt. 1/60 when omitted.
    dt: float | None = Field(default=None, gt=0, le=0.1)
    keys: list[str] = Field(default_factory=list, max_length=40)
    events: list[PyCanvasEvent] = Field(default_factory=list, max_length=200)


class PyCanvasStopRequest(BaseModel):
    session: str = ""


class PyWebStartRequest(BaseModel):
    """Run a Web (Python) step's app in a session of its own."""

    step_id: str = ""
    code: str = Field(default="", max_length=200_000)


class PyWebRequestRequest(BaseModel):
    """One request to make to a running app, as a browser would."""

    session: str = ""
    method: Literal["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"] = "GET"
    path: str = Field(default="/", max_length=2000)
    headers: dict[str, str] = Field(default_factory=dict, max_length=30)
    body: str = Field(default="", max_length=1_000_000)


class PyWebStopRequest(BaseModel):
    session: str = ""


class FlutterCheckRequest(BaseModel):
    """One Flutter question, and the choice picked for it."""

    question_id: str = ""
    answer: str = ""


class FlutterCheckResponse(BaseModel):
    passed: bool = False
    done: int = 0
    expect: str = ""
    answer: str = ""
    why: str = ""


class TraceCheckRequest(BaseModel):
    """One moment, and what you think the variable holds."""

    trace_id: str = ""
    answer: str = ""


class TraceCheckResponse(BaseModel):
    passed: bool = False
    done: int = 0
    expect: str = ""
    answer: str = ""
    why: str = ""


# ── Bug Hunt ─────────────────────────────────────────────────


class BugHuntTryRequest(BaseModel):
    """One hunt, and the arguments typed to call its function with."""

    hunt_id: str = ""
    args: str = ""


class BugHuntTryResponse(BaseModel):
    #: Whether this input shows the bug - decided by running the broken
    #: program and the correct answer and comparing them.
    reproduced: bool = False
    #: What the broken program gave, and what it should have given.
    got: Any = None
    want: Any = None
    #: An error the broken program raised on this input, if any.
    error: str = ""
    #: The call changed its argument when it should not have.
    changed: bool = False
    #: Why the input could not be tried at all - a typing mistake, or a
    #: value the function was never meant to take.
    problem: str = ""
    #: The arguments as they were read, for showing back.
    call: str = ""


class BugHuntLineRequest(BaseModel):
    hunt_id: str = ""
    line: int = 0


class BugHuntCauseRequest(BaseModel):
    hunt_id: str = ""
    cause: str = ""


class BugHuntStepResponse(BaseModel):
    right: bool = False
    #: Only filled when asked to show the answer, never on a wrong guess:
    #: telling you the line after one miss is the step done for you.
    reveal: Any = None


class BugHuntFixRequest(BaseModel):
    hunt_id: str = ""
    code: str = ""


class BugHuntFixResponse(BaseModel):
    passed: bool = False
    count: int = 0
    total: int = 0
    broke: str = ""
    results: list[KataCaseResult] = Field(default_factory=list)
    #: What was wrong, and the general lesson - sent once it passes.
    cause: str = ""
    lesson: str = ""
    done: int = 0


# ── Regex ────────────────────────────────────────────────────


class RegexCheckRequest(BaseModel):
    task_id: str = ""
    pattern: str = ""
    #: Picks the engine: JavaScript's RegExp for javascript and
    #: typescript, Python's re for everything else.
    language: str = "python"


class RegexRow(BaseModel):
    text: str = ""
    should_match: bool = False
    found: bool = False
    #: What group 1 captured, where the task asks for a capture.
    group: str | None = None
    want_group: str | None = None
    right: bool = False


class RegexCheckResponse(BaseModel):
    passed: bool = False
    broke: str = ""
    rows: list[RegexRow] = Field(default_factory=list)
    engine: str = ""
    #: Only sent on a pass.
    lesson: str = ""
    done: int = 0


# ── Two-part puzzles ─────────────────────────────────────────


class PuzzleCheckRequest(BaseModel):
    puzzle_id: str = ""
    part: int = 1
    code: str = ""
    language: str = "python"


class PuzzleCheckResponse(BaseModel):
    passed: bool = False
    count: int = 0
    total: int = 0
    broke: str = ""
    results: list[KataCaseResult] = Field(default_factory=list)
    #: What part two taught - only on a part-two pass.
    lesson: str = ""
    done: int = 0


# ── SQL case files ───────────────────────────────────────────


class TicketCheckRequest(BaseModel):
    project_id: str
    ticket_id: str
    code: str = Field(default="", max_length=200_000)


class TicketCaseResult(BaseModel):
    args: list[Any] = Field(default_factory=list)
    want: Any = None
    got: Any = None
    error: str = ""
    passed: bool = False
    changed: bool = False


class TicketFunctionResult(BaseModel):
    name: str
    params: list[str] = Field(default_factory=list)
    new: bool = False
    passed: bool = False
    broke: str = ""
    count: int = 0
    total: int = 0
    results: list[TicketCaseResult] = Field(default_factory=list)


class TicketCheckResponse(BaseModel):
    passed: bool
    broke: str = ""
    stdout: str = ""
    functions: list[TicketFunctionResult] = Field(default_factory=list)
    new_passed: bool = False
    kept_passed: bool = False
    lesson: str = ""
    done: int = 0


class CaseQueryRequest(BaseModel):
    case_id: str = ""
    sql: str = ""


class CaseQueryResponse(BaseModel):
    out: str = ""
    err: str = ""


class CaseAnswerRequest(BaseModel):
    case_id: str = ""
    step: int = 0
    answer: str = ""


class YourGameRequest(BaseModel):
    """Every /api/yourgame call; each reads only what it needs."""

    starter: str = ""
    mod: str = ""
    code: str = ""
    title: str = ""
    version: int = 0


class BreakItRequest(BaseModel):
    id: str = ""
    #: The arguments as typed (only /api/breakit/try reads it).
    input: str = ""


class FillGapRequest(BaseModel):
    """Which round it is (a page, a step from 0, and how many times another program was asked for), and what was typed."""

    language: str | None = None
    page: str = ""
    step: int = 0
    turn: int = 0
    typed: list[str] = []
    #: `piece` only: which gap, and whether to show the piece rather than hint at it.
    gap: int = 0
    show: bool = False
    #: `check` only: a piece was shown, so passing does not count.
    helped: bool = False


class WebLabHintRequest(BaseModel):
    id: str = ""


class WebLabFlagRequest(BaseModel):
    id: str = ""
    flag: str = ""


class CaseAnswerResponse(BaseModel):
    right: bool = False
    #: Sent only when right: the lesson, and on the last step the ending.
    lesson: str = ""
    ending: str = ""
    done: int = 0


class MomentumAwardRequest(BaseModel):
    """One real success, for Momentum. The client names it; the server prices it."""

    kind: str = ""
    key: str = ""


class GotchaAnswerRequest(BaseModel):
    """One answer to a Gotchas card: which option (0-3, as shown) was picked.

    `confidence` ("sure" or "guess"; anything else counts as none) and `note` (your own reasoning, trimmed and
    cut to 300 characters) are optional; the store cleans both, so a bad value is ignored, never a 422."""

    id: str = ""
    language: str = "python"
    chosen: int = -1
    confidence: Any = ""
    note: Any = ""


class GotchaRunRequest(BaseModel):
    """Run a card's own program for real (never arbitrary code: the card is named by id)."""

    id: str = ""
    language: str = "python"


class GotchaUserRequest(BaseModel):
    """A quiz the user found and typed or pasted in: the code, the options they saw, their guess."""

    language: str = "python"
    code: str = ""
    options: list[str] = []
    #: Index into `options` of the one they think is right, if they have a guess.
    guess: int | None = None
    why: str = ""
