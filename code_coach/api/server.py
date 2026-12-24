"""
FastAPI server for the Code Coach IAE.

  uvicorn code_coach.api.server:app --reload --host 127.0.0.1 --port 8765
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from code_coach import __version__
from code_coach.api.schemas import (
    ChatRequest,
    ChatResponse,
    CheckAnswerRequest,
    CheckAnswerResponse,
    CheckItem,
    DrillEvaluateRequest,
    DrillEvaluateResponse,
    ExplainRequest,
    ExplainResponse,
    GlossaryResponse,
    HealthResponse,
    KataCaseResult,
    KataCheckRequest,
    KataCheckResponse,
    PracticeSession,
    CssCheckRequest,
    CssCheckResponse,
    DrillCheckRequest,
    DrillCheckResponse,
    ErrorCheckRequest,
    ErrorCheckResponse,
    TraceCheckRequest,
    Word,
    CanvasCheckRequest,
    CanvasPageRequest,
    CanvasPassedRequest,
    PyCanvasStartRequest,
    PyCanvasStepRequest,
    PyCanvasStopRequest,
    PyWebRequestRequest,
    PyWebStartRequest,
    PyWebStopRequest,
    BrainClearedRequest,
    BrainResultRequest,
    BrainRunRequest,
    GotchaAnswerRequest,
    GotchaRunRequest,
    GotchaUserRequest,
    MomentumAwardRequest,
    CanvasCheckResponse,
    FlutterCheckRequest,
    FlutterCheckResponse,
    TraceCheckResponse,
    MagnetCheckRequest,
    MagnetCheckResponse,
    PredictCheckRequest,
    PredictCheckResponse,
    ProgressResponse,
    ProgressSettingsUpdate,
    LanguageInfo,
    SkillInfo,
    StudyInfo,
    VisualizeRequest,
    VisualizeResponse,
    WaypointInfo,
    WorkbookCheckRequest,
    WorkbookDraftRequest,
    WorkbookCheckResponse,
)
from code_coach.leetcode.bank import study_payload as leetcode_study_payload
from code_coach.curriculum.catalog import (
    catalog_payload,
    hint_lines_for_step,
    supports_for_build_step,
)
from code_coach.curriculum.runtime import (
    back_from_review,
    enter_review,
    get_active_drill,
    goto_lesson,
    goto_position,
    lesson_meta_for_drill,
    navigate_step,
)
from code_coach.dictation.bank import chat_reply
from code_coach.engine import run_code
from code_coach.practice.session import (
    coach_style_for,
    evaluate_drill,
    mark_drill_complete,
    progress_summary,
)
from code_coach.progress.store import active_store, StudentProgress
from code_coach.skills.catalog import get_skill, list_skills
from code_coach.skills.drills import get_drill, set_class1_batch
from code_coach.api.schemas import (
    GotoLessonRequest,
    GotoProblemRequest,
    HintInfo,
    HintsRequest,
    HintsResponse,
    NavigateRequest,
    ReviewRequest,
    SupportLinkInfo,
    TypingCatalogResponse,
    TypingCourseResponse,
    TypingDrillResponse,
    TypingGuideResponse,
    TypingRecordInfo,
    TypingRunRequest,
    TypingRunResponse,
    TypingModeInfo,
    TypingSectionInfo,
    TypingTargetInfo,
    BugHuntCauseRequest,
    BugHuntFixRequest,
    BugHuntFixResponse,
    BugHuntLineRequest,
    BugHuntStepResponse,
    BreakItRequest,
    FillGapRequest,
    YourGameRequest,
    BugHuntTryRequest,
    BugHuntTryResponse,
    CaseAnswerRequest,
    WebLabFlagRequest,
    WebLabHintRequest,
    CaseAnswerResponse,
    CaseQueryRequest,
    TicketCheckRequest,
    TicketCheckResponse,
    CaseQueryResponse,
    PuzzleCheckRequest,
    PuzzleCheckResponse,
    RegexCheckRequest,
    RegexCheckResponse,
    RegexRow,
    TypingShapeInfo,
    TypingShapesResponse,
    TypingThemeInfo,
)
from code_coach.typing.blends import split_id as split_theme_id
from code_coach.typing.drills import (
    MODES_BY_ID as TYPING_MODES_BY_ID,
    SECTIONS_BY_ID as TYPING_SECTIONS_BY_ID,
    THEMES_BY_ID as TYPING_THEMES_BY_ID,
    build_drill as build_typing_drill,
    catalog as typing_sections,
    teach_languages as typing_teach_languages,
    theme_catalog as typing_themes,
    theme_name_for,
    shape_catalog as typing_shape_catalog,
)
from code_coach.typing.guide import guide_payload
from code_coach.typing.records import Record, RecordStore
from code_coach.typing.keys import (
    FINGER_NAMES,
    SYMBOL_NAMES,
    finger_for,
    keyboard_payload,
)

def _warm_caches() -> None:
    """Answer the screens that are slow the first time, once, in the background.

    The workbook builds thousands of reference programs, and a few screens ask
    the machine which compilers exist; both are remembered after the first
    answer, so the first person to open one used to wait for all of it. Doing
    it once right after the server starts (and again after every restart, which
    happens whenever a source file changes) means nobody does.
    """
    import threading

    def run() -> None:
        for name, call in (
            ("session", lambda: session_queue(20)),
            ("predict", predict_list),
            ("katas", kata_list),
            ("magnets", magnet_list),
            ("workbook (python)", lambda: workbook("python")),
            ("workbook (javascript)", lambda: workbook("javascript")),
        ):
            try:
                call()
            except Exception:  # a warm-up must never stop the server
                logging.getLogger(__name__).exception("warming %s failed", name)

    threading.Thread(target=run, daemon=True, name="warm-caches").start()


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    _warm_caches()
    yield


app = FastAPI(
    title="Code Coach",
    description="Coach-first Integrated Agent Environment API",
    version=__version__,
    lifespan=_lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Only these hostnames may reach the API. CORS is browser-only and doesn't stop
# a DNS-rebinding attack (a malicious page whose domain resolves to 127.0.0.1):
# the browser would send that domain in the Host header, and this rejects it.
# The server executes student code, so keeping the surface to real localhost
# clients matters.
_ALLOWED_HOSTNAMES = {"127.0.0.1", "localhost", "::1"}


def host_allowed(host_header: str) -> bool:
    """True if a request's Host header is a real localhost client. An empty
    header is allowed (some probes omit it); any other hostname is rejected."""
    hostname = host_header.rsplit(":", 1)[0] if host_header else ""
    hostname = hostname.strip("[]")  # unwrap IPv6 literal
    return not hostname or hostname in _ALLOWED_HOSTNAMES


@app.middleware("http")
async def _guard_host(request: Request, call_next):
    if not host_allowed(request.headers.get("host", "")):
        return JSONResponse(
            status_code=403,
            content={"detail": "Forbidden: unexpected Host header."},
        )
    return await call_next(request)


_store = active_store()


def _progress_response() -> ProgressResponse:
    p = _store.load()
    return ProgressResponse(**progress_summary(p))


def _session_from_progress() -> PracticeSession:
    progress = _store.load()

    # A class with no material in the chosen language would hand out Python
    # exercises to type into a .dart file. Move to one that exists instead.
    from code_coach.curriculum.catalog import (
        class_available_in,
        first_class_for_language,
    )

    lang_id = getattr(progress, "language", "python") or "python"
    current_class = progress.curriculum_class or "foundations"
    if not class_available_in(current_class, lang_id):
        progress.curriculum_class = first_class_for_language(lang_id)
        progress.curriculum_lesson = 1
        progress.current_drill_id = None
        progress.review_skill = None
        _store.save(progress)

    drill = get_active_drill(progress)
    if progress.current_drill_id != drill.id:
        progress.current_drill_id = drill.id
        _store.save(progress)

    from code_coach.languages import get_language

    lang = get_language(getattr(progress, "language", None))
    skill = get_skill(drill.skill)
    level = progress.coach_level
    meta = lesson_meta_for_drill(drill.id, progress)
    role = meta["lesson_role"]

    steps: list[WaypointInfo] = []
    for i, s in enumerate(drill.steps):
        hint_lines = hint_lines_for_step(drill, i)
        raw_supports = supports_for_build_step(drill.id, i)
        supports = [SupportLinkInfo(**x) for x in raw_supports]
        kind = "build" if role == "build" else "dictation"
        raw_study = leetcode_study_payload(
            getattr(s, "pattern_id", None),
            getattr(s, "problem_number", None),
            lang.id,
        )
        steps.append(
            WaypointInfo(
                id=s.id,
                label=s.label,
                tip=getattr(s, "why", None) or getattr(s, "concept", None),
                keyboard_tip=getattr(s, "hint", None),
                hint_lines=hint_lines,
                supports=supports,
                kind=kind,
                study=StudyInfo(**raw_study) if raw_study else None,
            )
        )

    title = meta.get("display_title") or drill.title
    if role == "build":
        level_for_style = max(level, 2)
    else:
        level_for_style = 1 if role in ("dictation", "review") else level

    # Lesson 1 of every class is the endless type-along fallback layer.
    endless = int(meta.get("lesson_number") or 1) == 1 and role == "dictation"

    # How big this class really is, and where this window of 8 sits in it. The
    # window counter alone resets to 1/8 every time you load more, which reads
    # as going back to the start when you've actually moved forward.
    class_total, class_position = 0, 0
    if endless:
        from code_coach.dictation.bank import WINDOW_SIZE
        from code_coach.fundamentals.base import window_start

        class_id_now = progress.curriculum_class or "foundations"
        d_level_now = max(1, min(5, int(getattr(progress, "dictation_level", 1) or 1)))
        class_total = _class_material_total(class_id_now, lang.id, d_level_now)
        if class_total:
            # Where this window actually starts in the class, worked out the
            # same way the window itself is cut. Deriving it from `len(steps)`
            # instead was wrong for the short final window of a class, which
            # then reported itself as line 1.
            class_position = window_start(
                class_total,
                batch=progress.batch_for(class_id_now),
                count=WINDOW_SIZE,
            )
    d_level = max(1, min(5, int(getattr(progress, "dictation_level", 1) or 1)))
    from code_coach.dictation.bank import DICTATION_LEVEL_LABELS

    return PracticeSession(
        drill_id=drill.id,
        title=title,
        skill=drill.skill,
        skill_name=skill.name if skill else drill.skill,
        difficulty=drill.difficulty,
        prompt=drill.prompt,
        starter=drill.starter,
        steps=steps,
        mode=progress.mode,
        coach_level=level_for_style,
        coach_style=coach_style_for(level_for_style),
        meter=level_for_style,
        progress=_progress_response(),
        is_lesson=True,
        class_id=meta["class_id"],
        class_number=int(meta.get("class_number") or 1),
        class_name=meta["class_name"],
        lesson_number=meta["lesson_number"],
        lesson_role=role,
        is_review=role == "review",
        can_go_lesson_2=True,
        curriculum=catalog_payload(lang.id),
        exercise_count=len(steps),
        class_total=class_total,
        class_position=class_position,
        window=(
            progress.batch_for(progress.curriculum_class or "foundations")
            if endless
            else 0
        ),
        endless=endless,
        dictation_level=d_level,
        dictation_level_label=DICTATION_LEVEL_LABELS.get(d_level, f"Level {d_level}"),
        lines_done=progress.lines_for(meta["class_id"]),
        language=lang.id,
        editor_language=lang.monaco,
        can_visualize="tracer" in lang.ready,
        can_explain="explainer" in lang.ready,
    )


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(ok=True, version=__version__)


@app.get("/api/typing/catalog", response_model=TypingCatalogResponse)
def typing_catalog() -> TypingCatalogResponse:
    """Sections, the modes each one supports, and the keyboard to draw."""
    return TypingCatalogResponse(
        sections=[
            TypingSectionInfo(
                id=s["id"],
                name=s["name"],
                description=s["description"],
                modes=[TypingModeInfo(**m) for m in s["modes"]],
            )
            for s in typing_sections()
        ],
        themes=[TypingThemeInfo(**t) for t in typing_themes()],
        teach_languages=typing_teach_languages(),
        keyboard=keyboard_payload(),
        fingers=FINGER_NAMES,
        names=dict(SYMBOL_NAMES),
    )


_typing_records = RecordStore()


def _record_info(record: Record) -> TypingRecordInfo:
    """Attach display names, so the board reads without a second lookup."""
    section = TYPING_SECTIONS_BY_ID.get(record.section)
    mode = TYPING_MODES_BY_ID.get(record.mode)
    return TypingRecordInfo(
        section=record.section,
        mode=record.mode,
        section_name=section.name if section else record.section,
        mode_name=mode.name if mode else record.mode,
        best_wpm=record.best_wpm,
        best_accuracy=record.best_accuracy,
        best_reaction_ms=record.best_reaction_ms,
        best_streak=record.best_streak,
        runs=record.runs,
        total_keys=record.total_keys,
        last_wpm=record.last_wpm,
        last_accuracy=record.last_accuracy,
        updated=record.updated,
    )


@app.get("/api/typing/course", response_model=TypingCourseResponse)
def typing_course() -> TypingCourseResponse:
    """The numbered path through the keyboard, with your progress folded in."""
    from dataclasses import asdict

    from code_coach.typing.course import course_payload

    records = {
        f"{r.section}:{r.mode}": asdict(r) for r in _typing_records.all_records()
    }
    return TypingCourseResponse(**course_payload(records))


@app.get("/api/typing/records", response_model=list[TypingRecordInfo])
def typing_records() -> list[TypingRecordInfo]:
    """Every section-and-mode you've finished a run on, best first."""
    return [_record_info(r) for r in _typing_records.all_records()]


@app.post("/api/typing/records", response_model=TypingRunResponse)
def typing_submit_run(body: TypingRunRequest) -> TypingRunResponse:
    """Record a finished run and report what it beat."""
    if body.section not in TYPING_SECTIONS_BY_ID:
        raise HTTPException(
            status_code=404, detail=f"no typing section {body.section!r}"
        )
    if body.mode not in TYPING_MODES_BY_ID:
        raise HTTPException(status_code=404, detail=f"no typing mode {body.mode!r}")
    record, improvement = _typing_records.submit(
        section=body.section,
        mode=body.mode,
        wpm=body.wpm,
        accuracy=body.accuracy,
        reaction_ms=body.reaction_ms,
        streak=body.streak,
        keystrokes=body.keystrokes,
        when=datetime.now().isoformat(timespec="seconds"),
    )
    return TypingRunResponse(
        record=_record_info(record),
        beat_wpm=improvement.wpm,
        beat_accuracy=improvement.accuracy,
        beat_reaction=improvement.reaction,
        beat_streak=improvement.streak,
    )


@app.get("/api/typing/guide", response_model=TypingGuideResponse)
def typing_guide() -> TypingGuideResponse:
    """Finger assignments, technique and the FAQ — the teaching half."""
    return TypingGuideResponse(**guide_payload())


@app.get("/api/typing/shapes", response_model=TypingShapesResponse)
def typing_shapes(theme: str = "pycode") -> TypingShapesResponse:
    """Which shapes this theme can drill, for the Same Shape picker.

    Its own endpoint rather than a field on the catalogue, because the
    answer depends on the theme and the theme changes while the app is
    open. Folding it into the catalogue would mean either shipping the
    shapes of all sixty-odd themes on every load, or a catalogue that
    goes stale the moment somebody changes the text.
    """
    for part in split_theme_id(theme):
        if part not in TYPING_THEMES_BY_ID:
            raise HTTPException(
                status_code=404, detail=f"no typing theme {part!r}"
            )
    return TypingShapesResponse(
        theme=theme,
        shapes=[TypingShapeInfo(**s) for s in typing_shape_catalog(theme)],
    )


@app.get("/api/typing/drill", response_model=TypingDrillResponse)
def typing_drill(
    section: str,
    mode: str,
    theme: str = "mixed",
    seed: str = "typing",
    count: int = 30,
    shape: str = "",
) -> TypingDrillResponse:
    """One generated run. `seed` varies the draw, so a retry isn't identical."""
    if section not in TYPING_SECTIONS_BY_ID:
        raise HTTPException(status_code=404, detail=f"no typing section {section!r}")
    if mode not in TYPING_MODES_BY_ID:
        raise HTTPException(status_code=404, detail=f"no typing mode {mode!r}")
    # A theme may name several, comma separated, which is how the
    # picker asks for Python lore and Python code in one pool. Every
    # named part has to exist; an unknown one is still a 404, because
    # silently dropping it would serve a drill nobody asked for.
    for part in split_theme_id(theme):
        if part not in TYPING_THEMES_BY_ID:
            raise HTTPException(
                status_code=404, detail=f"no typing theme {part!r}"
            )
    drill = build_typing_drill(
        section, mode, theme_id=theme, seed=seed,
        count=max(4, min(count, 120)),
        # Not validated against the theme here. A shape that this theme
        # does not have falls back to the draw, because the picker can
        # hold a stale id for a second after the text is changed and a
        # 404 mid-drill would be the wrong answer to that.
        shape_id=shape,
    )
    return TypingDrillResponse(
        id=drill.id,
        section=drill.section,
        section_name=TYPING_SECTIONS_BY_ID[drill.section].name,
        mode=drill.mode,
        mode_name=TYPING_MODES_BY_ID[drill.mode].name,
        theme=drill.theme,
        # Not a lookup: a blended drill's theme id is not a key in the
        # catalogue, and the drill already knows what it is called.
        theme_name=theme_name_for(drill.theme),
        description=drill.description,
        hidden=drill.hidden,
        scoring=drill.scoring,  # type: ignore[arg-type]
        targets=[
            TypingTargetInfo(
                text=t.text,
                prompt=t.prompt,
                shift=t.shift,
                note=t.note,
                # The finger for the first character, which is the one the
                # keyboard highlights when the target comes up.
                finger=finger_for(t.text[0]) if t.text else "th",
            )
            for t in drill.targets
        ],
    )


@app.get("/api/skills", response_model=list[SkillInfo])
def skills() -> list[SkillInfo]:
    return [
        SkillInfo(
            id=s.id,
            name=s.name,
            description=s.description,
            order=s.order,
            base_difficulty=s.base_difficulty,
        )
        for s in list_skills()
    ]


@app.get("/api/languages", response_model=list[LanguageInfo])
def languages() -> list[LanguageInfo]:
    """Languages the drills can be written in.

    Only Python is implemented; the rest are listed with a note saying what's
    missing, so the picker shows the roadmap instead of hiding it.
    """
    from code_coach.languages import languages_payload

    return [LanguageInfo(**x) for x in languages_payload()]


@app.get("/api/progress", response_model=ProgressResponse)
def get_progress() -> ProgressResponse:
    return _progress_response()


@app.put("/api/progress", response_model=ProgressResponse)
def update_progress(body: ProgressSettingsUpdate) -> ProgressResponse:
    progress = _store.load()
    if body.mode is not None:
        progress.mode = body.mode
    # coach_level preferred; difficulty accepted as alias
    level = body.coach_level if body.coach_level is not None else body.difficulty
    if level is not None:
        progress.coach_level = max(1, min(2, int(level)))
    if body.selected_skills is not None:
        progress.selected_skills = list(body.selected_skills)
    if body.language is not None:
        # Refuse rather than silently store a language with no drills behind
        # it — the picker would then look like it worked.
        from code_coach.languages import get_language

        lang = get_language(body.language)
        if lang.id != body.language or not lang.available:
            raise HTTPException(
                status_code=400,
                detail=lang.note or f"{body.language} isn't available yet.",
            )
        progress.language = lang.id
    if body.dictation_level is not None:
        progress.dictation_level = max(1, min(5, int(body.dictation_level)))
        # New difficulty → fresh endless window at this level, in the class
        # the student is currently practicing (each class has its own endless
        # Lesson 1 now).
        class_id = progress.curriculum_class or "foundations"
        batch = progress.bump_batch(class_id)
        progress.curriculum_lesson = 1
        progress.review_skill = None
        progress.current_drill_id = None
        if class_id == "foundations":
            set_class1_batch(
                seed="local-student",
                batch=batch,
                level=progress.dictation_level,
            )
    # Changing path mode/skills refreshes current; coach level keeps the same drill
    if body.mode is not None or body.selected_skills is not None:
        progress.current_drill_id = None
    _store.save(progress)
    return _progress_response()


@app.get("/api/practice/current", response_model=PracticeSession)
def practice_current() -> PracticeSession:
    return _session_from_progress()


def _class_material_total(class_id: str, language: str, level: int) -> int:
    """How many type-along units this class holds, or 0 when it has no end.

    Python's fundamentals are generated from combinatorial pools with a seeded
    RNG, so there is genuinely no last line to reach. Every other class draws
    from a declared bank — the LeetCode solutions, and the per-language
    fundamentals in code_coach/fundamentals — and those run out.
    """
    if class_id.startswith("lc-"):
        from code_coach.leetcode.bank import unit_count

        return unit_count(class_id, level)

    from code_coach.fundamentals.base import CLASS_IDS, material_count

    if language == "python" or class_id not in CLASS_IDS:
        return 0
    return material_count(language, class_id, level)


def _next_class_after(
    class_id: str, progress: StudentProgress, batch: int, level: int
) -> str | None:
    """The class to move on to, once this one's material is used up.

    Returns None while there's more of this class left, for classes with no
    fixed end (Python's Foundations generates its lines), and at the last
    class — where there is nowhere further to go and wrapping is the right
    behaviour.
    """
    from code_coach.curriculum.catalog import classes_for_language
    from code_coach.dictation.bank import WINDOW_SIZE

    language = getattr(progress, "language", "python") or "python"
    total = _class_material_total(class_id, language, level)
    # The window is trimmed to fit a small class, so the stride is whichever
    # is smaller. Using the nominal eight here meant a four-answer class was
    # counted as finished after half a pass.
    stride = min(WINDOW_SIZE, total) or WINDOW_SIZE
    if not total or batch * stride < total:
        return None

    ids = [c.id for c in classes_for_language(language)]
    if class_id not in ids:
        return None
    position = ids.index(class_id)
    return ids[position + 1] if position + 1 < len(ids) else None


@app.post("/api/practice/more", response_model=PracticeSession)
def practice_more_lines() -> PracticeSession:
    """Next window of the current class's Lesson-1 type-along (endless)."""
    from code_coach.dictation.bank import WINDOW_SIZE
    from code_coach.fundamentals.base import window_start

    progress = _store.load()
    class_id = progress.curriculum_class or "foundations"
    language = getattr(progress, "language", "python") or "python"
    progress.curriculum_lesson = 1
    progress.review_skill = None
    level = max(1, min(5, int(getattr(progress, "dictation_level", 1) or 1)))

    # Count the finished window toward this class's lifetime lines — what it
    # actually held, since the last window of a class stops at the end of the
    # material rather than being padded back out to eight.
    total = _class_material_total(class_id, language, level)
    served = WINDOW_SIZE
    if total:
        start = window_start(
            total, batch=progress.batch_for(class_id), count=WINDOW_SIZE
        )
        served = min(WINDOW_SIZE, total - start)
    progress.add_lines(class_id, served)
    batch = progress.bump_batch(class_id)

    # A class with a declared bank holds a fixed set of answers. Once you've
    # been through them, looping back to the top is busywork — the next class
    # is the point. Python's fundamentals are generated rather than declared,
    # so those are the ones with no end to reach.
    graduated = _next_class_after(class_id, progress, batch, level)
    if graduated:
        goto_position(progress, class_id=graduated, lesson_number=1)
        progress.exercise_index = 0
        _store.save(progress)
        return _session_from_progress()
    if class_id == "foundations":
        set_class1_batch(seed="local-student", batch=batch, level=level)
        progress.current_drill_id = "class-1-dictation"
    else:
        # get_active_drill regenerates the window for this class/batch
        progress.current_drill_id = None
    progress.exercise_index = 0
    _store.save(progress)
    return _session_from_progress()


@app.post("/api/practice/goto-problem", response_model=PracticeSession)
def practice_goto_problem(body: GotoProblemRequest) -> PracticeSession:
    """Open the type-along for one problem, from a lesson.

    Returns the session with `jump_to_exercise` set to where the problem sits
    in the window, so the client can land on it rather than on the window's
    first line.
    """
    from code_coach.leetcode.bank import batch_holding, has_own_bank

    progress = _store.load()
    language = getattr(progress, "language", "python") or "python"
    level = max(1, min(5, int(getattr(progress, "dictation_level", 1) or 1)))

    # Without its own bank there is no problem to open, and the session that
    # would come back is the fundamentals one — so the link used to land you
    # on "Hello, world!" with nothing said. Better to name the reason.
    if not has_own_bank(language):
        raise HTTPException(
            status_code=409,
            detail=(
                f"The problems aren't written in {language} yet, so this one "
                "can't be opened here. Switch language to work through it."
            ),
        )

    found = batch_holding(body.pattern_id, body.problem_number, level, language)
    if found is None:
        raise HTTPException(
            status_code=404,
            detail=(
                f"#{body.problem_number} isn't in {body.pattern_id} at this "
                "difficulty."
            ),
        )
    batch, offset = found

    goto_position(progress, class_id=body.pattern_id, lesson_number=1)
    progress.set_batch(body.pattern_id, batch)
    progress.current_drill_id = None
    progress.exercise_index = offset
    _store.save(progress)

    session = _session_from_progress()
    session.jump_to_exercise = offset
    return session


@app.post("/api/hints", response_model=HintsResponse)
def hints(body: HintsRequest) -> HintsResponse:
    """Reminders about code that will not run.

    Free mode turns the coach off, and this is deliberately not the coach:
    it says nothing about whether you solved anything, only that a quote is
    open or a bracket never closes. Empty most of the time, which is the
    point — a hint on working code is worse than no hint.
    """
    from code_coach.syntax_hints import hints_for

    found = hints_for(body.code or "", body.language or "python")
    return HintsResponse(
        hints=[HintInfo(line=h.line, message=h.message) for h in found]
    )


def _viewing_language(asked: str | None) -> str:
    """Which language a reading screen should show.

    The reading screens carry a language picker of their own, so they can ask
    for one explicitly. Asking beats the stored value because the two round
    trips race otherwise: the panel refetches as soon as the switch is
    acknowledged, which can be before the save has landed. An unknown name
    falls back rather than 404s — the sheet or the topics simply come back
    for the stored language.
    """
    from code_coach.languages import LANGUAGES

    if asked and any(lang.id == asked for lang in LANGUAGES):
        return asked
    progress = _store.load()
    return getattr(progress, "language", "python") or "python"


@app.get("/api/reference")
def reference(language: str | None = None) -> dict:
    """The cheat sheet for the language being practised.

    A desk mat rather than a lesson: the lines worth having in your head,
    densest and most-used first. Flashcards are drawn from the same entries,
    so there is one place to add something rather than two.
    """
    from code_coach.reference import sheet_for

    language = _viewing_language(language)
    sheet = sheet_for(language)
    if sheet is None:
        # Better to say so than to quietly hand over another language's.
        return {"language": language, "sections": [], "has_sheet": False}
    return {
        "language": language,
        "has_sheet": True,
        "sections": [
            {
                "name": section.name,
                "blurb": section.blurb,
                "entries": [
                    {"code": e.code, "note": e.note} for e in section.entries
                ],
            }
            for section in sheet.sections
        ],
    }


@app.get("/api/concepts")
def concepts(language: str | None = None) -> list[dict]:
    """The concept questions, grouped by topic.

    The half of a systems or quant interview that is not a coding problem —
    what happens on a page fault, why acquire and release come in pairs, what
    a branch misprediction costs. Most of it is about the machine and goes to
    everybody; the one topic on the language's own semantics follows whichever
    language you are in, so a Python student is not opened on the rule of five.
    """
    from code_coach.concepts import payload

    return payload(_viewing_language(language))


class ConceptMarkRequest(BaseModel):
    key: str = ""
    verdict: str = "seen"


@app.get("/api/concepts/progress")
def concepts_progress() -> dict:
    """Which questions you revealed (`seen`), said you knew (`had`) or want again (`again`): lists of keys."""
    from code_coach.concepts import store

    return store.summary()


@app.post("/api/concepts/mark")
def concepts_mark(body: ConceptMarkRequest) -> dict:
    """Record a verdict on one question (seen / had / again). Unknown key or verdict: 400."""
    from code_coach.concepts import store

    try:
        return store.mark(body.key, body.verdict)
    except KeyError:
        raise HTTPException(status_code=400, detail="No such question.")
    except ValueError:
        raise HTTPException(status_code=400, detail="The verdict is seen, had or again.")


@app.get("/api/slides")
def slides_list(language: str | None = None) -> dict:
    """The slide decks for a language: passive, watch-only tutorials.

    A language with no decks yet gets an empty list, never an error, so the
    screen can say so and offer Python.
    """
    from code_coach import slides

    return slides.list_payload(_viewing_language(language))


@app.get("/api/slides/{deck_id}")
def slides_deck(deck_id: str) -> dict:
    """One whole deck (every slide), with its language's colouring rules."""
    from code_coach import slides

    found = slides.deck(deck_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"no slide deck {deck_id!r}")
    return slides.deck_payload(found)


@app.get("/api/workbook")
def workbook(language: str | None = None) -> dict:
    """The workbook: pages of small exercises you solve by typing.

    Everything else in the app is material to read or type along with. This is
    the part where you are given a sentence and an empty editor and have to
    produce the thing yourself, a dozen times, with one detail changing each
    time.
    """
    from code_coach.languages import get_language
    from code_coach.workbook import has_workbook, payload

    language = _viewing_language(language)
    # The screen writes the name into a sentence ("Write it in Rust"), so it
    # needs the one with the capital letter rather than the id.
    lang = get_language(language)
    name = lang.name
    # Whether Watch it run can answer here, asked of the language rather
    # than written down on the screen. It was hard-coded to Python there,
    # which left the button greyed out in JavaScript and Dart — both of
    # which have had a tracer for as long as the button has existed.
    can_trace = "tracer" in lang.ready
    if not has_workbook(language):
        # Better than a page of exercises that cannot be written.
        return {
            "language": language,
            "language_name": name,
            "has_workbook": False,
            "can_trace": can_trace,
            "pages": [],
            "done": [],
        }
    progress = _store.load()
    return {
        "language": language,
        "language_name": name,
        "has_workbook": True,
        "can_trace": can_trace,
        "pages": payload(language),
        "done": progress.workbook_for(language),
        # Where to open. Empty means the student has not started, so the
        # screen falls back to page one on its own.
        "at": progress.workbook_page_for(language),
        # What they wrote, per exercise. Their own work is worth keeping and
        # is the one thing here they cannot get back any other way.
        "answers": progress.workbook_answers_for(language),
        # Bash exercises are about files, so the screen shows the ones every script starts with.
        "files": _practice_files() if language == "bash" else [],
    }


def _practice_files() -> list[dict]:
    from code_coach.bashbox import files

    return [{"path": path, "text": text} for path, text in files().items()]


@app.post("/api/workbook/check", response_model=WorkbookCheckResponse)
def workbook_check(body: WorkbookCheckRequest) -> WorkbookCheckResponse:
    """Run what the student typed and compare what it printed.

    Deliberately not a check on the code itself. There are several right ways
    to print the numbers 1 to 5 and all of them should pass; what is being
    asked is whether the program does what the sentence said.
    """
    from code_coach.workbook import exercise as find_exercise
    from code_coach.workbook import has_workbook, judge, page as find_page

    language = _viewing_language(body.language)
    if not has_workbook(language):
        raise HTTPException(
            status_code=409, detail=f"No workbook for {language}"
        )
    found = find_exercise(body.page_id, body.exercise_id)
    if found is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown exercise {body.exercise_id}"
        )
    # A page the language is not offered has no reference answer in it, so
    # there is nothing to mark against. This used to be covered by the
    # has_workbook gate above — every language either had the whole shared
    # tier or nothing at all — and stopped being true when SQL arrived with
    # pages of its own and none of anyone else's.
    # Asking whether a reference exists, rather than reading the page's
    # language list: an empty list means "every language the workbook
    # covers", which stopped meaning "every language with these shapes" the
    # moment SQL arrived sharing none of them. The reference is the rule
    # that cannot drift, and it is the same one pages() uses.
    if found.answer(language) is None:
        raise HTTPException(
            status_code=409,
            detail=f"{body.page_id} has no {language} answer",
        )

    verdict = judge(body.code, language, found.expect)
    passed = verdict["passed"]

    progress = _store.load()
    # Where you were is worth keeping whether or not the answer was right —
    # coming back to the page you were stuck on is the point.
    if not body.review:
        progress.set_workbook_page(language, body.page_id)
    # And so is what you wrote. This used to keep only correct answers, on the
    # grounds that the file should be a record of your work rather than your
    # typos; the effect was that going to another exercise and back threw away
    # everything you had not yet got right, which is exactly the work you most
    # wanted back.
    # (In shuffle only a right answer is kept: a wrong go at an old exercise
    # must not overwrite the answer you got right on that page.)
    if passed or not body.review:
        progress.remember_workbook_answer(language, found.id, body.code)
    if passed:
        progress.mark_workbook(language, found.id)
    _store.save(progress)

    progress = _store.load()
    done = set(progress.workbook_for(language))
    holding = find_page(body.page_id)
    on_page = [e.id for e in holding.exercises] if holding else []
    return WorkbookCheckResponse(
        **verdict,
        done_on_page=sum(1 for e in on_page if e in done),
        page_total=len(on_page),
    )


@app.post("/api/workbook/draft")
def workbook_draft(body: WorkbookDraftRequest) -> dict:
    """Keep what is in the box, without running it.

    Typing is the work, so it should survive leaving the exercise — whether
    or not it was ever checked, and whether or not it was right. The screen
    sends this shortly after you stop typing and again on the way out of an
    exercise, so what comes back is what you left.
    """
    from code_coach.workbook import exercise as find_exercise
    from code_coach.workbook import has_workbook

    language = _viewing_language(body.language)
    if not has_workbook(language):
        raise HTTPException(
            status_code=409, detail=f"No workbook for {language}"
        )
    found = find_exercise(body.page_id, body.exercise_id)
    if found is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown exercise {body.exercise_id}"
        )

    progress = _store.load()
    progress.set_workbook_page(language, body.page_id)
    progress.remember_workbook_answer(language, found.id, body.code)
    _store.save(progress)
    return {"saved": True}


@app.get("/api/lessons")
def lessons(language: str | None = None) -> list[dict]:
    """Every pattern lesson, for the Lessons screen.

    Not tied to the drill you are on: this is the reading, browsed on its own,
    the way the typing trainer is its own place rather than a panel.
    """
    from code_coach.leetcode.bank import lessons_catalogue

    return lessons_catalogue(_viewing_language(language))


@app.get("/api/curriculum")
def curriculum_tree() -> list[dict]:
    progress = _store.load()
    return catalog_payload(getattr(progress, "language", "python") or "python")


@app.post("/api/practice/goto-lesson", response_model=PracticeSession)
def practice_goto_lesson(body: GotoLessonRequest) -> PracticeSession:
    progress = _store.load()
    if body.class_delta or body.lesson_delta:
        navigate_step(
            progress,
            class_delta=int(body.class_delta or 0),
            lesson_delta=int(body.lesson_delta or 0),
        )
    else:
        goto_position(
            progress,
            class_id=body.class_id,
            lesson_number=body.lesson_number,
        )
    _store.save(progress)
    return _session_from_progress()


@app.post("/api/practice/navigate", response_model=PracticeSession)
def practice_navigate(body: NavigateRequest) -> PracticeSession:
    """Free jump: class / lesson (exercise index is client-side)."""
    progress = _store.load()
    if body.class_delta or body.lesson_delta:
        navigate_step(
            progress,
            class_delta=int(body.class_delta or 0),
            lesson_delta=int(body.lesson_delta or 0),
        )
    else:
        goto_position(
            progress,
            class_id=body.class_id,
            lesson_number=body.lesson_number,
        )
    if body.exercise_index is not None:
        progress.exercise_index = max(0, int(body.exercise_index))
    _store.save(progress)
    return _session_from_progress()


@app.post("/api/practice/review", response_model=PracticeSession)
def practice_review(body: ReviewRequest) -> PracticeSession:
    """Click Hint → supporting Lesson 1 skill practice."""
    progress = _store.load()
    enter_review(progress, body.skill_id)
    drill = get_active_drill(progress)
    if drill is None or not drill.id.startswith("review-"):
        raise HTTPException(status_code=404, detail=f"No review for {body.skill_id}")
    _store.save(progress)
    return _session_from_progress()


@app.post("/api/practice/back", response_model=PracticeSession)
def practice_back() -> PracticeSession:
    """Return from supporting lesson to Lesson 2 (or prior)."""
    progress = _store.load()
    back_from_review(progress)
    _store.save(progress)
    return _session_from_progress()


@app.post("/api/practice/check-answer", response_model=CheckAnswerResponse)
def practice_check_answer(body: CheckAnswerRequest) -> CheckAnswerResponse:
    """Diff the student's attempt against a problem's reference solution.

    This is the self-check path: the drill's own grader is verbatim (Lesson 1)
    or structural (Lesson 3), so neither tells you which line of YOUR answer is
    off. Here the whole solution is the target, and the reply names the first
    line that differs.
    """
    from code_coach.dictation.bank import check_block
    from code_coach.leetcode.problems import get_pattern
    from code_coach.practice.adapt import line_diff_note

    if not body.pattern_id or body.problem_number is None:
        raise HTTPException(status_code=400, detail="Need pattern_id and problem_number.")
    pattern = get_pattern(body.pattern_id)
    problem = (
        next((p for p in pattern.problems if p.number == body.problem_number), None)
        if pattern
        else None
    )
    if problem is None:
        raise HTTPException(
            status_code=404, detail=f"No problem {body.problem_number}"
        )

    code = body.code or ""
    matches = check_block(code, problem.code)
    note = "" if matches else (line_diff_note(code, problem.code) or "")
    return CheckAnswerResponse(
        ok=True,
        matches=matches,
        note=note,
        solution=problem.code,
        title=problem.label,
    )


@app.post("/api/visualize", response_model=VisualizeResponse)
def visualize(body: VisualizeRequest) -> VisualizeResponse:
    """Step-by-step picture of the data while the code runs.

    Complements /api/explain: that one says what each line means, this one says
    what `left`, `seen` and the node pointers actually held at each step.
    """
    from code_coach.languages import get_language
    from code_coach.leetcode.study import brief_for, demo_call_for
    from code_coach.visualize import suggest_call, trace_code

    # Python is traced with sys.settrace and JavaScript with Node's inspector.
    # Everything else has no tracer, and feeding one a SQL query produced
    # "SyntaxError: invalid syntax", which says nothing useful about why.
    # What the request asked for, falling back to the language being
    # worked in. A screen showing a snippet in a language of its own has
    # to be able to say so: the JavaScript predict puzzles would
    # otherwise be traced as Python and fail on the first line.
    lang = get_language(
        body.language or getattr(_store.load(), "language", "python"))
    if "tracer" not in lang.ready:
        return VisualizeResponse(
            ok=False,
            error=(
                f"Code tracing works in Python and JavaScript — it steps "
                f"through the program as it executes, and there's no tracer "
                f"for {lang.name} yet."
            ),
        )

    code = body.code or ""
    call = (body.call or "").strip()

    if not call and lang.id == "python":
        # A hand-written call wins: these are the problems whose input is a
        # structure (a tree, a linked list, a class) that no amount of parsing
        # the example can build. They're written in Python, so they're only
        # usable when Python is what's running.
        call = demo_call_for(body.problem_number)
    if not call:
        examples: list[str] = []
        if body.problem_number is not None:
            brief = brief_for(body.problem_number)
            if brief:
                examples = list(brief.examples)
        call = suggest_call(code, examples, language=lang.id)

    result = trace_code(code, call=call, language=lang.id)
    error = result.get("error")
    if isinstance(error, dict):
        # Node's tracer reports a thrown error as {type, message, line}; the
        # response wants text. Left as a dict, any JavaScript that threw
        # (a SyntaxError included) was an Internal Server Error.
        where = f" on line {error['line']}" if error.get("line") else ""
        error = f"{error.get('type') or 'Error'}{where}: {error.get('message', '')}"
        result = {**result, "error": error}
    return VisualizeResponse(
        ok=bool(result.get("ok")),
        steps=result.get("steps", []),
        truncated=bool(result.get("truncated")),
        stdout=result.get("stdout", ""),
        stderr=result.get("stderr", ""),
        error=result.get("error"),
        call=call,
        final=result.get("final"),
    )


@app.post("/api/chat", response_model=ChatResponse)
def chat(body: ChatRequest) -> ChatResponse:
    """Local tips chatbot (keyboard + Python FAQ)."""
    return ChatResponse(reply=chat_reply(body.message or ""))


@app.post("/api/explain", response_model=ExplainResponse)
def explain(body: ExplainRequest) -> ExplainResponse:
    """Plain-English walkthrough of the student's current code + why it
    outputs what it does. Local AST + traced run — no cloud AI.

    Every reader's answer gets the glossary's `words` added HERE, once, so a new
    language's explainer needs no glossary code of its own."""
    from code_coach import glossary
    from code_coach.languages import LANGUAGES, get_language

    # What the request asked for, when it names a language we have; otherwise
    # the one being worked in. (get_language alone would turn a typo into
    # Python, which is worse than the saved language.)
    asked = (body.language or "").strip().lower()
    if asked not in {x.id for x in LANGUAGES}:
        asked = ""
    lang = get_language(asked or getattr(_store.load(), "language", "python"))
    response = _explain_with(body, lang, asked)
    glossary_language = glossary.language_for(lang.id)
    # A language with a glossary but no reader yet (Dart) still gets its words: they are about the code, not
    # about the missing walkthrough, and the "no reader" summary says so honestly.
    if response.ok or (glossary_language and ("explainer" not in lang.ready or _is_react_code(body.code))):
        response.words = [
            Word(**glossary.payload(w))
            for w in glossary.find_words(body.code or "", glossary_language, context=body.context or None)
        ]
    return response


@app.get("/api/glossary", response_model=GlossaryResponse)
def glossary_words(language: str = "", term: str = "", context: str = "") -> GlossaryResponse:
    """Glossary entries, for "see also" links and the Brain Drills "Words in this question" line.

    `term` (an id, a display term or another spelling) gives that one entry; `context` (a Brain
    Drills activity id) gives the words that activity teaches; neither gives the whole language.
    Never an error: an unknown language or word is just an empty list."""
    from code_coach import glossary

    lang = glossary.language_for(language)
    if term.strip():
        found = glossary.lookup(lang, term)
        items = [found] if found else []
    elif context.strip():
        items = glossary.words_for_context(context, lang)
    else:
        items = glossary.all_entries(lang)
    return GlossaryResponse(words=[Word(**glossary.payload(w)) for w in items])


def _is_react_code(code: str) -> bool:
    """React code (a module with a default export, or an import from react): JavaScript's reader cannot read JSX."""
    import re

    from code_coach.react.runner import is_react

    return is_react(code or "") or bool(re.search(r'from\s+["\']react(?:-dom)?(?:/[\w-]+)?["\']', code or ""))


def _explain_with(body: ExplainRequest, lang, asked: str) -> ExplainResponse:
    """The reader for `lang` (Python's, JavaScript's, ...), without the glossary."""
    from code_coach.explain import explain_code
    from code_coach.languages import LANGUAGES

    if "explainer" not in lang.ready:
        # Reading the code needs a reader for that language. Without this,
        # PostgreSQL came back as "Python can't run this — there's a syntax error",
        # which blames the student for writing correct SQL. The sentence is built from the
        # languages that DO have a reader, so it stays true as readers are added.
        order = ["python", "javascript", "dart", "c", "sql", "rust"]
        have = [x for x in LANGUAGES if "explainer" in x.ready]
        have.sort(key=lambda x: order.index(x.id) if x.id in order else len(order))
        names = [x.name.replace(" (Flutter)", "") for x in have]
        listed = ", ".join(names[:-1]) + f" and {names[-1]}" if len(names) > 1 else "".join(names)
        return ExplainResponse(
            ok=False,
            summary=(
                f"Explain my code works in {listed} so far — "
                f"there's no reader for {lang.name} yet."
            ),
        )

    if lang.id in ("javascript", "typescript") and _is_react_code(body.code):
        # JavaScript's reader does not know JSX (it read `<p>` as "is less than p is greater than"), so React code
        # has a reader of its own: components, hooks and JSX, and a real run in headless Chrome for the output note
        # (code_coach/explain_jsx.py).
        from code_coach.explain_jsx import explain_jsx

        return ExplainResponse(**explain_jsx(body.code or ""))

    if lang.id in ("dart", "c", "sql", "rust"):
        # Dart (and Flutter widget code), C, SQLite's SQL and Rust: read statement by statement, and run for real
        # for the output note (code_coach/explain_dart.py, explain_c.py, explain_sql.py, explain_rust.py).
        if lang.id == "dart":
            from code_coach.explain_dart import explain_dart as reader
        elif lang.id == "c":
            from code_coach.explain_c import explain_c as reader
        elif lang.id == "rust":
            from code_coach.explain_rust import explain_rust as reader
        else:
            from code_coach.explain_sql import explain_sql as reader
        return ExplainResponse(**reader(body.code or "", context=body.context or ""))

    if lang.id in ("javascript", "typescript"):
        from code_coach.explain_js import explain_js
        from code_coach.visualize import suggest_call, trace_code

        code = body.code or ""
        # A traced run lets the explanation talk about what actually happened,
        # not only what the code says — the same pairing the Python explainer
        # uses. Without a call there's nothing to run but the definitions, so
        # the walkthrough stands on its own rather than reporting a non-run.
        call = suggest_call(code, [], language=lang.id)
        # A screen that names its own language is showing a whole program (a
        # drill's snippet), so with no function to call the program itself is
        # what gets run; the editor's code may be definitions only.
        trace = (
            trace_code(code, call=call, language=lang.id)
            if call or (asked and code.strip())
            else None
        )
        return ExplainResponse(**explain_js(code, trace))

    return ExplainResponse(**explain_code(body.code or ""))


@app.post("/api/practice/next", response_model=PracticeSession)
def practice_next() -> PracticeSession:
    """Advance: Foundations L1 stays endless (more lines); else Lesson 1 → 2."""
    progress = _store.load()
    if progress.review_skill:
        back_from_review(progress)
        _store.save(progress)
        return _session_from_progress()
    class_id = progress.curriculum_class or "foundations"
    lesson = int(progress.curriculum_lesson or 1)
    # Foundations type-along never auto-graduates — load next window
    if class_id == "foundations" and lesson <= 1:
        return practice_more_lines()
    if lesson <= 1:
        goto_lesson(progress, 2)
        _store.save(progress)
        return _session_from_progress()
    # Already on lesson 2+ — stay / no-op session
    return _session_from_progress()


@app.post("/api/practice/evaluate", response_model=DrillEvaluateResponse)
def practice_evaluate(body: DrillEvaluateRequest) -> DrillEvaluateResponse:
    drill = get_drill(body.drill_id)
    progress = _store.load()
    if drill is None:
        # Endless per-class windows live in the dynamic registry; after a
        # server restart the client may evaluate before refetching the
        # session. Regenerate from saved progress.
        candidate = get_active_drill(progress)
        if candidate is not None and candidate.id == body.drill_id:
            drill = candidate
    if drill is None:
        raise HTTPException(status_code=404, detail=f"Unknown drill {body.drill_id}")
    stdout, stderr, exit_code = "", "", 0
    if body.run:
        stdout, stderr, exit_code = run_code(
            body.code, language=getattr(progress, "language", "python")
        )

    scored = evaluate_drill(
        drill,
        body.code,
        coach_level=progress.coach_level,
        stdout=stdout,
        stderr=stderr,
        exit_code=exit_code,
        ran=body.run,
        exercise_index=body.exercise_index,
    )

    just_completed = False
    progress_resp = None
    if scored["complete"]:
        prev = progress.completed_drills.get(drill.id)
        already = prev.count if prev else 0
        if already == 0:
            mark_drill_complete(progress, drill)
            just_completed = True
            _store.save(progress)
        progress_resp = ProgressResponse(**progress_summary(_store.load()))

    return DrillEvaluateResponse(
        drill_id=drill.id,
        title=drill.title,
        skill=drill.skill,
        difficulty=drill.difficulty,
        prompt=drill.prompt,
        code=body.code,
        stdout=stdout,
        stderr=stderr,
        exit_code=exit_code,
        ran=body.run,
        checks=[CheckItem(**c) for c in scored["checks"]],
        passed=scored["passed"],
        total=scored["total"],
        complete=scored["complete"],
        coach_level=scored["coach_level"],
        coach_style=scored["coach_style"],
        next_label=scored["next_label"],
        next_concept=scored["next_concept"],
        next_why=scored["next_why"],
        next_hint=scored["next_hint"],
        next_example=scored["next_example"],
        next_suggest=scored["next_suggest"],
        next_vocab=scored.get("next_vocab"),
        accepts_own_values=True,
        observation=scored.get("observation"),
        guidance=scored.get("guidance"),
        adapt_example=scored.get("adapt_example"),
        tone=scored.get("tone"),
        status=scored.get("status"),
        just_completed=just_completed,
        progress=progress_resp,
        requirements=scored.get("requirements"),
    )


@app.post("/api/practice/complete", response_model=PracticeSession)
def practice_complete_and_next(body: DrillEvaluateRequest) -> PracticeSession:
    """Mark drill complete (if steps pass) and advance."""
    drill = get_drill(body.drill_id)
    if drill is None:
        raise HTTPException(status_code=404, detail=f"Unknown drill {body.drill_id}")
    progress = _store.load()
    scored = evaluate_drill(drill, body.code, coach_level=progress.coach_level)
    if not scored["complete"]:
        raise HTTPException(
            status_code=400,
            detail="Drill not complete yet — finish all steps first.",
        )
    progress = _store.load()
    mark_drill_complete(progress, drill)
    progress.current_drill_id = None
    _store.save(progress)
    return practice_next()


# ── Katas ────────────────────────────────────────────────────
#
# The other half of problem solving, and the half this app did not have.
# Everywhere else asks a program to print something; here the student
# writes a function and it is called with inputs they did not choose,
# which is what Codewars and freeCodeCamp do and is the only way an edge
# case is ever met.


@app.get("/api/kata")
def kata_list() -> dict:
    """Every kata, grouped the way the screen shows them."""
    from code_coach.kata import (
        families,
        kata_language_of,
        katas,
        languages,
    )

    saved = _store.load()
    counts, last = saved.kata_counts(), saved.kata_last()
    return {
        # The languages on offer, so the screen can filter rather than
        # making someone scroll past fifty-five to reach the eight they
        # came for.
        "languages": list(languages()),
        "families": [
            {
                "name": family,
                "language": kata_language_of(family),
                "katas": [
                    {
                        "id": k.id,
                        "name": k.name,
                        "brief": k.brief,
                        "signature": k.signature,
                        "example": k.example,
                        "hint": k.hint,
                        "cases": len(k.cases),
                        # Filled in for the broken ones, empty for the
                        # rest, which is what the screen keys off.
                        "start": k.start,
                        # What the program does today, for a Change it
                        # drill - the request means nothing without it.
                        "was": k.was,
                        "done": counts.get(k.id, 0),
                        "last": last.get(k.id, ""),
                        "level": k.level,
                    }
                    for k in katas(family)
                ],
            }
            for family in families()
        ]
    }


@app.get("/api/kata/answer")
def kata_answer(kata_id: str = "") -> dict:
    """The worked answer, asked for rather than shipped with the list.

    Its own request on purpose. Sending every answer with the list would
    put them all in the browser whether or not anyone wanted them, and
    the point of the button is that looking is a decision you make.
    """
    from code_coach.kata import kata as find_kata

    found = find_kata(kata_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown form {kata_id}")
    return {"id": found.id, "answer": found.reference()}


@app.post("/api/kata/check", response_model=KataCheckResponse)
def kata_check(body: KataCheckRequest) -> KataCheckResponse:
    """Run the student's function against every case and say which failed."""
    from code_coach.kata import harness, judge, kata as find_kata

    found = find_kata(body.kata_id)
    if found is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown form {body.kata_id}"
        )

    # The kata's own language, not Python. This was hard-coded from
    # when Python was the only one, so every JavaScript kata was run
    # through the Python interpreter and came back as "this did not
    # run" whatever was typed into it.
    stdout, stderr, exit_code = run_code(
        harness(found, body.code), language=found.language
    )
    outcome = judge(found, stdout, stderr, exit_code)
    done = 0
    if outcome.passed:
        # Counted here rather than on the screen, so the number survives
        # a reload and a different browser.
        progress = _store.load()
        done = progress.record_kata(found.id)
        _store.save(progress)
    # Whatever the student printed themselves, without the driver's line.
    theirs = stdout.split("<<<KATA>>>")[0]
    return KataCheckResponse(
        passed=outcome.passed,
        count=outcome.count,
        total=len(found.cases),
        broke=outcome.broke,
        stdout=theirs,
        bug=found.bug if outcome.passed else "",
        # Held back until it passes, like the name of a bug: reading why
        # the change had to be that way before making it gives it away.
        change=found.change if outcome.passed else "",
        done=done,
        results=[
            KataCaseResult(
                args=list(r.args),
                want=r.want,
                got=r.got,
                error=r.error,
                passed=r.passed,
                changed=r.changed,
            )
            for r in outcome.results
        ],
    )


# ── Predict the output ───────────────────────────────────────
#
# The other question. The katas ask you to write a function; this asks
# what a piece of correct Python actually does, which is where the gap
# between what you meant and what the language does shows up.


@app.get("/api/predict")
def predict_list() -> dict:
    """Every puzzle, grouped, without its answer.

    The answer is deliberately absent. It is the whole exercise, and a
    payload carrying it is a payload someone can read instead of
    thinking.
    """
    from code_coach.kata.predict import (
        language_of,
        predict_families,
        puzzles,
    )

    saved = _store.load()
    counts, last = saved.predict_counts(), saved.predict_last()
    return {
        "families": [
            {
                "name": family,
                # A family never mixes languages, so this belongs on the
                # family rather than being repeated on every puzzle.
                "language": language_of(family),
                "puzzles": [
                    {
                        "id": p.id,
                        "name": p.name,
                        "code": p.code,
                        "done": counts.get(p.id, 0),
                        "last": last.get(p.id, ""),
                        "level": p.level,
                    }
                    for p in puzzles(family)
                ],
            }
            for family in predict_families()
        ]
    }


@app.post("/api/predict/check", response_model=PredictCheckResponse)
def predict_check(body: PredictCheckRequest) -> PredictCheckResponse:
    """Compare the guess with what the snippet prints."""
    from code_coach.kata.predict import puzzle as find_puzzle

    found = find_puzzle(body.puzzle_id)
    if found is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown puzzle {body.puzzle_id}"
        )
    # Trailing blank lines and stray spaces at the ends of lines are not
    # the thing being tested, and failing someone for one would teach
    # them to distrust the marker rather than to read the code.
    def tidy(text: str) -> str:
        lines = text.replace("\r\n", "\n").split("\n")
        return "\n".join(line.rstrip() for line in lines).strip()

    if found.language == "sql":
        # A SQL answer is a result table: only its rows' values are marked (header, dashes and alignment are not
        # the question). See kata/predict_sql.sql_same.
        from code_coach.kata.predict_sql import sql_same

        passed = sql_same(body.guess, found.expect)
    else:
        passed = tidy(body.guess) == tidy(found.expect)
    done = 0
    if passed:
        progress = _store.load()
        done = progress.record_predict(found.id)
        _store.save(progress)
    return PredictCheckResponse(
        passed=passed,
        done=done,
        expect=found.expect,
        guess=body.guess,
        why=found.why,
    )


@app.get("/api/css")
def css_list() -> dict:
    """Every CSS quiz, grouped, with the choices and without the answer.

    The choices come from the quiz rather than being assembled here,
    because they are sorted on the way out and that sort is what stops
    the answer's position giving it away. Assembling them in a second
    place would be a second chance to lose that.
    """
    from code_coach.css import HINTS, css_families, quizzes
    from code_coach.explain_web import explain_web

    saved = _store.load()
    counts, last = saved.css_counts(), saved.css_last()
    return {
        "families": [
            {
                "name": family,
                "quizzes": [
                    {
                        "id": q.id,
                        "name": q.name,
                        "html": q.html,
                        "css": q.css,
                        "target": q.target,
                        "prop": q.prop,
                        "choices": list(q.choices),
                        "page": q.page(),
                        "done": counts.get(q.id, 0),
                        "last": last.get(q.id, ""),
                        "level": q.level,
                        "hint": HINTS.get(q.family, ""),
                        "explain": explain_web(q.html, q.css),
                    }
                    for q in quizzes(family)
                ],
            }
            for family in css_families()
        ]
    }


@app.post("/api/css/check", response_model=CssCheckResponse)
def css_check(body: CssCheckRequest) -> CssCheckResponse:
    """Compare the pick with what Chromium computed.

    Nothing runs here. The answer was measured once by
    tools/verify_css.py and the suite holds it to that measurement, so
    marking is a comparison against evidence rather than against an
    opinion about how the cascade ought to work.
    """
    from code_coach.css import quiz as find_quiz

    found = find_quiz(body.quiz_id)
    if found is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown quiz {body.quiz_id}"
        )
    passed = body.choice.strip() == found.expect
    done = 0
    if passed:
        progress = _store.load()
        done = progress.record_css(found.id)
        _store.save(progress)
    return CssCheckResponse(
        passed=passed,
        done=done,
        expect=found.expect,
        choice=body.choice,
        why=found.why,
    )


@app.get("/api/drills")
def drill_list() -> dict:
    """Every typing drill, grouped, with the code you are copying.

    The code is in the payload on purpose — unlike the katas and the
    quizzes, this is not a question with an answer to protect. You are
    copying the thing in front of you, and hiding it would leave
    nothing to copy.
    """
    from code_coach.explain_web import explain_drill
    from code_coach.markup import drill_families, drills

    saved = _store.load()
    counts, last = saved.markup_counts(), saved.markup_last()
    return {
        "families": [
            {
                "name": family,
                "drills": [
                    {
                        "id": d.id,
                        "name": d.name,
                        "code": d.code,
                        "note": d.note,
                        "wrapper": d.wrapper,
                        "lines": d.lines,
                        "done": counts.get(d.id, 0),
                        "last": last.get(d.id, ""),
                        "level": d.level,
                        "explain": explain_drill(d.code),
                    }
                    for d in drills(family)
                ],
            }
            for family in drill_families()
        ]
    }


@app.post("/api/drills/check", response_model=DrillCheckResponse)
def drill_check(body: DrillCheckRequest) -> DrillCheckResponse:
    """Compare what was typed with the drill, character for character.

    Both sides go through the same tidying, which forgives line endings
    and trailing spaces and forgives nothing else. On a mismatch the
    answer is the first line that differs rather than a diff of the
    whole thing: you are about to type it again, so what you need is
    the one place to look.
    """
    from code_coach.markup import drill as find_drill
    from code_coach.markup import tidy

    found = find_drill(body.drill_id)
    if found is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown drill {body.drill_id}"
        )
    want, got = tidy(found.code), tidy(body.typed)
    if want == got:
        progress = _store.load()
        done = progress.record_markup(found.id)
        _store.save(progress)
        return DrillCheckResponse(passed=True, done=done)

    want_lines, got_lines = want.split("\n"), got.split("\n")
    where = 0
    for i in range(max(len(want_lines), len(got_lines))):
        a = want_lines[i] if i < len(want_lines) else ""
        b = got_lines[i] if i < len(got_lines) else ""
        if a != b:
            where = i + 1
            break
    return DrillCheckResponse(
        passed=False,
        first_wrong_line=where,
        want_line=want_lines[where - 1] if where <= len(want_lines) else "",
        typed_line=got_lines[where - 1] if where <= len(got_lines) else "",
    )


def _magnet_board(m) -> dict:
    """The jumbled lines, and where each one belongs.

    `slots[i]` is the intended stage and the place inside it for
    `pieces[i]`. It is what the Hint button needs to make one correct
    move; the screen never shows it any other way. It is a learning app,
    so the answer being in the payload is acceptable.
    """
    shuffled = list(m.shuffled())
    pool: list[tuple[int, int, str]] = []
    for stage, (_, lines) in enumerate(m.stages):
        pool.extend((stage, at, line) for at, line in enumerate(lines))
    slots = []
    for line in shuffled:
        # Identical lines are interchangeable: hand out the places in order.
        i = next(i for i, (_, _, text) in enumerate(pool) if text == line)
        stage, at, _ = pool.pop(i)
        slots.append({"stage": stage, "at": at})
    return {"pieces": shuffled, "slots": slots}


@app.get("/api/magnets")
def magnet_list() -> dict:
    """Every puzzle, with its magnets jumbled.

    Jumbled here rather than on the screen, and jumbled afresh on every
    request: the finished order never leaves the server, and coming
    back to a puzzle gives you a new arrangement rather than the one
    you have already learned the shape of.
    """
    from code_coach.magnets import magnet_families, magnets

    saved = _store.load()
    counts, last = saved.magnet_counts(), saved.magnet_last()
    return {
        "families": [
            {
                "name": family,
                "magnets": [
                    {
                        "id": m.id,
                        "name": m.name,
                        "note": m.note,
                        "language": m.language,
                        **_magnet_board(m),
                        # What it prints, shown from the start: the check
                        # is output-based, and reasoning back from the
                        # output is the main clue there is.
                        "expect": m.expect.strip(),
                        "labels": list(m.labels),
                        # How many lines each stage holds (empty slots on
                        # the board).
                        "sizes": [count for _, count in m.plan],
                        "done": counts.get(m.id, 0),
                        "last": last.get(m.id, ""),
                        "level": m.level,
                    }
                    for m in magnets(family)
                ],
            }
            for family in magnet_families()
        ]
    }


@app.post("/api/magnets/check", response_model=MagnetCheckResponse)
def magnet_check(body: MagnetCheckRequest) -> MagnetCheckResponse:
    """Run what was arranged, and compare what it printed.

    Not a comparison of line orders. There is always more than one
    arrangement that works — a function declaration is hoisted, two
    independent statements can go either way round — and failing those
    would teach you to guess at the author's preference rather than at
    what the language does. Any arrangement that prints the right thing
    is right, because it is.
    """
    from code_coach.engine import run_code
    from code_coach.magnets import magnet as find_magnet
    from code_coach.magnets import same_pieces

    found = find_magnet(body.magnet_id)
    if found is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown puzzle {body.magnet_id}"
        )
    if not same_pieces(found, list(body.lines)):
        return MagnetCheckResponse(
            broke=(
                "Those are not this puzzle's magnets — every piece has "
                "to be used, once each."
            ),
            expect=found.expect,
        )

    out, err, exit_code = run_code(
        "\n".join(body.lines), language=found.language)
    printed = out.replace("\r\n", "\n").strip()
    if exit_code != 0:
        return MagnetCheckResponse(
            broke=_tidy_magnet_error(err) or "That arrangement did not run.",
            printed=printed,
            expect=found.expect,
        )

    passed = printed == found.expect.strip()
    done = 0
    if passed:
        progress = _store.load()
        done = progress.record_magnet(found.id)
        _store.save(progress)
    return MagnetCheckResponse(
        passed=passed,
        done=done,
        printed=printed,
        expect=found.expect,
        why=found.note if passed else "",
    )


def _tidy_magnet_error(detail: str) -> str:
    """Take the scratch file and the runtime's sign-off out of an error.

    The path goes for the same reason as in the kata marker: it is true
    and unhelpful, and naming a file in the system temp directory reads
    as though the mistake is somewhere the person has never been.

    The trailer goes because a misplaced line here is a normal event
    rather than a crash — this is the mode where putting a line in the
    wrong stage is supposed to fail — and "Node.js v26.6.0" under the
    message makes an ordinary wrong answer look like the tool broke.
    What is worth reading is the line and the reason.
    """
    from code_coach.kata import _tidy

    keep = [
        line for line in _tidy(detail).splitlines()
        if not line.strip().startswith("Node.js v")
    ]
    return "\n".join(keep).strip()


@app.get("/api/errors")
def error_list() -> dict:
    """Every crash, with its message and without its answers.

    The program and the message are the question and have to be here.
    The line it blames, the right reading and the fix are the answer —
    and the fix says the answer in prose, which is the easy one to
    leave in by accident.
    """
    from code_coach.errors import crash_families, crashes

    saved = _store.load()
    counts, last = saved.error_counts(), saved.error_last()
    return {
        "families": [
            {
                "name": family,
                "crashes": [
                    {
                        "id": c.id,
                        "name": c.name,
                        "code": c.code,
                        "message": c.message,
                        "language": c.language,
                        "choices": list(c.choices),
                        "lines": len(c.numbered),
                        "done": counts.get(c.id, 0),
                        "last": last.get(c.id, ""),
                        "level": c.level,
                    }
                    for c in crashes(family)
                ],
            }
            for family in crash_families()
        ]
    }


@app.post("/api/errors/check", response_model=ErrorCheckResponse)
def error_check(body: ErrorCheckRequest) -> ErrorCheckResponse:
    """Mark the two halves separately, and say what to do about it."""
    from code_coach.errors import crash as find_crash

    found = find_crash(body.crash_id)
    if found is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown crash {body.crash_id}"
        )
    line_right = body.line == found.line
    meaning_right = body.meaning.strip() == found.meaning
    passed = line_right and meaning_right
    done = 0
    if passed:
        progress = _store.load()
        done = progress.record_error(found.id)
        _store.save(progress)
    return ErrorCheckResponse(
        passed=passed,
        done=done,
        line_right=line_right,
        meaning_right=meaning_right,
        line=found.line,
        meaning=found.meaning,
        fix=found.fix,
    )


def _hunt_or_404(hunt_id: str):
    from code_coach.bughunt import hunt as find_hunt

    found = find_hunt(hunt_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown hunt {hunt_id}")
    return found


def _show_call(found, args: tuple) -> str:
    """The call as it would be written in the hunt's own language."""
    import json as _json

    if found.language == "python":
        shown = ", ".join(repr(a) for a in args)
    else:
        shown = ", ".join(_json.dumps(a) for a in args)
    return f"{found.name}({shown})"


@app.get("/api/bughunt")
def bughunt_list() -> dict:
    """Every hunt: the report and the program, and none of the answers.

    The report, the program and the explanations on offer are the
    question. The fixed program, the line it changes, the cause and the
    lesson are the answer, and none of them are here - the fixed program
    in particular is the whole answer in one field, which is the easy
    one to leave in by accident.
    """
    from code_coach.bughunt import hunt_families, hunts

    saved = _store.load()
    counts, last = saved.bughunt_counts(), saved.bughunt_last()
    return {
        "families": [
            {
                "name": family,
                "hunts": [
                    {
                        "id": h.id,
                        "title": h.title,
                        "language": h.language,
                        "level": h.level,
                        "report": h.report,
                        "name": h.name,
                        "signature": h.signature,
                        "arity": len(h.params),
                        "code": h.start,
                        "choices": list(h.choices),
                        "hint": h.hint,
                        "cases": len(h.cases),
                        "done": counts.get(h.id, 0),
                        "last": last.get(h.id, ""),
                    }
                    for h in hunts(family)
                ],
            }
            for family in hunt_families()
        ]
    }


@app.post("/api/bughunt/try", response_model=BugHuntTryResponse)
def bughunt_try(body: BugHuntTryRequest) -> BugHuntTryResponse:
    """Call the broken program with an input, and say if the bug shows.

    The engine decides, not a list of accepted answers: the broken
    program runs, the oracle is asked, and the two are compared. Any
    input that shows the bug counts, which is how reproducing works for
    real - there is no single right input to guess.
    """
    from code_coach.bughunt import BadInput, parse_args, try_input

    found = _hunt_or_404(body.hunt_id)
    try:
        args = parse_args(body.args, len(found.params), found.name)
        attempt = try_input(found, args)
    except BadInput as problem:
        return BugHuntTryResponse(problem=str(problem))
    return BugHuntTryResponse(
        reproduced=attempt.reproduced,
        got=attempt.got,
        want=attempt.want,
        error=attempt.error,
        changed=attempt.changed,
        call=_show_call(found, args),
    )


@app.post("/api/bughunt/line", response_model=BugHuntStepResponse)
def bughunt_line(body: BugHuntLineRequest) -> BugHuntStepResponse:
    """Whether this is the line the fix changes. Line 0 asks to be shown."""
    found = _hunt_or_404(body.hunt_id)
    if body.line == 0:
        return BugHuntStepResponse(right=False, reveal=list(found.bug_lines))
    return BugHuntStepResponse(right=body.line in found.bug_lines)


@app.post("/api/bughunt/cause", response_model=BugHuntStepResponse)
def bughunt_cause(body: BugHuntCauseRequest) -> BugHuntStepResponse:
    """Whether this is what is actually wrong. Empty asks to be shown."""
    found = _hunt_or_404(body.hunt_id)
    if not body.cause.strip():
        return BugHuntStepResponse(right=False, reveal=found.cause)
    return BugHuntStepResponse(right=body.cause.strip() == found.cause)


@app.post("/api/bughunt/fix", response_model=BugHuntFixResponse)
def bughunt_fix(body: BugHuntFixRequest) -> BugHuntFixResponse:
    """Run the fixed program against every case, the old ones included."""
    from code_coach.bughunt import run_cases

    found = _hunt_or_404(body.hunt_id)
    outcome = run_cases(found, body.code)
    done = 0
    if outcome.passed:
        progress = _store.load()
        done = progress.record_bughunt(found.id)
        _store.save(progress)
    return BugHuntFixResponse(
        passed=outcome.passed,
        count=outcome.count,
        total=len(found.cases),
        broke=outcome.broke,
        results=[
            KataCaseResult(
                args=list(r.args), want=r.want, got=r.got,
                error=r.error, passed=r.passed, changed=r.changed,
            )
            for r in outcome.results
        ],
        cause=found.cause if outcome.passed else "",
        lesson=found.lesson if outcome.passed else "",
        done=done,
    )


@app.get("/api/bughunt/answer")
def bughunt_answer(hunt_id: str = "") -> dict:
    """The fixed program, asked for rather than shipped with the list."""
    found = _hunt_or_404(hunt_id)
    return {"code": found.fixed}


# ── Regex ────────────────────────────────────────────────────


def _regex_or_404(task_id: str):
    from code_coach.regex import task

    found = task(task_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown regex task {task_id}")
    return found


@app.get("/api/regex")
def regex_list() -> dict:
    """Every task: the strings on both sides, and not the answer."""
    from code_coach.regex import families, tasks

    saved = _store.load()
    counts, last = saved.regex_counts(), saved.regex_last()
    return {
        "families": [
            {
                "name": family,
                "tasks": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "level": t.level,
                        "brief": t.brief,
                        "match": list(t.match),
                        "skip": list(t.skip),
                        "capture": dict(t.capture),
                        "hint": t.hint,
                        "done": counts.get(t.id, 0),
                        "last": last.get(t.id, ""),
                    }
                    for t in tasks(family)
                ],
            }
            for family in families()
        ]
    }


@app.post("/api/regex/check", response_model=RegexCheckResponse)
def regex_check(body: RegexCheckRequest) -> RegexCheckResponse:
    """Run the pattern in the real engine of the language picked."""
    from code_coach.regex import check, engine_for

    found = _regex_or_404(body.task_id)
    engine = engine_for(body.language)
    verdict = check(found, body.pattern, engine)
    done = 0
    if verdict.passed:
        progress = _store.load()
        done = progress.record_regex(found.id)
        _store.save(progress)
    return RegexCheckResponse(
        passed=verdict.passed,
        broke=verdict.broke,
        rows=[
            RegexRow(text=text, should_match=should, found=hit, group=group,
                     want_group=want, right=right)
            for text, should, hit, group, want, right in verdict.rows
        ],
        engine=engine,
        lesson=found.lesson if verdict.passed else "",
        done=done,
    )


@app.get("/api/regex/answer")
def regex_answer(task_id: str = "") -> dict:
    return {"answer": _regex_or_404(task_id).answer}


# ── Two-part puzzles ─────────────────────────────────────────


def _puzzle_or_404(puzzle_id: str):
    from code_coach.puzzles import puzzle

    found = puzzle(puzzle_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown puzzle {puzzle_id}")
    return found


def _puzzle_language(language: str) -> str:
    from code_coach.puzzles import supports

    if not supports(language):
        raise HTTPException(
            status_code=400, detail=f"Puzzles are not written in {language} yet")
    return language


@app.get("/api/puzzles")
def puzzle_list() -> dict:
    """Every puzzle, both parts' briefs, and none of the answers.

    Part two's brief is sent too: the screen keeps it behind part one,
    and knowing the question early is no help with part one anyway.
    """
    from code_coach.puzzles import NAMES, dart_signature, puzzles, supports

    saved = _store.load()
    counts, last = saved.puzzle_counts(), saved.puzzle_last()

    def dart(p, n: int) -> dict:
        types, returns = dart_signature(p, n)
        return {"types": list(types), "returns": returns}

    return {
        "languages": [lang for lang in NAMES if supports(lang)],
        "names": {lang: list(names) for lang, names in NAMES.items()},
        "puzzles": [
            {
                "id": p.id,
                "title": p.title,
                "level": p.level,
                "story": p.story,
                "parts": [
                    {"brief": part.brief, "example": part.example,
                     "params": list(part.params), "dart": dart(p, n)}
                    for n, part in ((1, p.one), (2, p.two))
                ],
                "done": counts.get(p.id, 0),
                "last": last.get(p.id, ""),
            }
            for p in puzzles()
        ],
    }


@app.post("/api/puzzles/check", response_model=PuzzleCheckResponse)
def puzzle_check(body: PuzzleCheckRequest) -> PuzzleCheckResponse:
    """Run one part's cases. The puzzle counts as done when part two passes."""
    from code_coach.puzzles import run_part

    found = _puzzle_or_404(body.puzzle_id)
    language = _puzzle_language(body.language)
    part = 2 if body.part == 2 else 1
    outcome = run_part(found, part, body.code, language)
    done = 0
    if outcome.passed and part == 2:
        progress = _store.load()
        done = progress.record_puzzle(found.id)
        _store.save(progress)
    return PuzzleCheckResponse(
        passed=outcome.passed,
        count=outcome.count,
        total=len(found.part(part).cases),
        broke=outcome.broke,
        results=[
            KataCaseResult(
                args=list(r.args), want=r.want, got=r.got,
                error=r.error, passed=r.passed, changed=r.changed,
            )
            for r in outcome.results
        ],
        lesson=found.lesson if outcome.passed and part == 2 else "",
        done=done,
    )


@app.get("/api/puzzles/answer")
def puzzle_answer(puzzle_id: str = "", part: int = 1, language: str = "python") -> dict:
    from code_coach.puzzles import answer_for

    found = _puzzle_or_404(puzzle_id)
    return {"code": answer_for(found, 2 if part == 2 else 1, _puzzle_language(language))}


# ── Quests (code_coach/quests) ──────────────────────────────


@app.get("/api/quests")
def quest_log() -> dict:
    """The quest log: every quest with its chapters, objectives, done marks (read from each mode) and the next one."""
    from code_coach import quests

    progress = _store.load()
    return {**quests.log(progress), "language": progress.language}


@app.get("/api/quests/history")
def quest_history() -> dict:
    """What you have played, grouped like the quest log (plus "Elsewhere"), each with its checks and last day."""
    from code_coach import quests

    progress = _store.load()
    return {**quests.history(progress), "language": progress.language}


# ── Your game (code_coach/yourgame) ──────────────────────────


@app.get("/api/yourgame")
def yourgame_state() -> dict:
    """Your game, its hand of cards, the starters, and the harness the preview loads."""
    from code_coach.canvas import harness_source
    from code_coach.yourgame import store

    return {**store.overview(), "harness": harness_source()}


@app.post("/api/yourgame/{action}")
def yourgame_do(action: str, body: YourGameRequest) -> dict:
    from code_coach.yourgame import store

    actions = {
        "pick": lambda: store.pick(body.starter, body.title),
        "save": lambda: store.save(body.starter, body.code),
        "name": lambda: store.rename(body.title),
        "deal": store.deal,
        "ask": lambda: store.ask(body.mod),
        "check": lambda: store.finish(body.starter, body.mod, body.code),
        "idea": lambda: store.own_idea(body.starter, body.title, body.code),
        "restore": lambda: store.restore(body.version),
    }
    if action not in actions:
        raise HTTPException(status_code=404, detail="Not something Your game does")
    try:
        return actions[action]()
    except store.Refused as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


# ── Break it (code_coach/breakit) ────────────────────────────


def _breakit_or_404(round_id: str):
    from code_coach import breakit

    found = breakit.get(round_id)
    if found is None:
        raise HTTPException(status_code=404, detail="No such round")
    return found


@app.get("/api/breakit")
def breakit_overview(language: str | None = None) -> dict:
    """The rounds for the app's language (none for a language without any) and the Breaker's kit."""
    from code_coach.breakit import language_for, store

    return store.overview(language_for(language))


@app.post("/api/breakit/try")
def breakit_try(body: BreakItRequest) -> dict:
    """Call the round's function with what was typed. `refused` says why an input is outside the promise."""
    from code_coach.breakit import BadInput, store

    found = _breakit_or_404(body.id)
    try:
        return {"refused": "", **store.attempt(found, body.input)}
    except BadInput as e:
        return {"refused": str(e)}
    except RuntimeError as e:
        return {"refused": f"The code could not be run: {e}"}


@app.post("/api/breakit/hint")
def breakit_hint(body: BreakItRequest) -> dict:
    from code_coach.breakit import store

    return store.hint(_breakit_or_404(body.id))


@app.post("/api/breakit/show")
def breakit_show(body: BreakItRequest) -> dict:
    """Show a crack whose hint was not enough. It never counts as found."""
    from code_coach.breakit import store

    return store.reveal(_breakit_or_404(body.id))


# ── Fill the gap (code_coach/fillgap) ────────────────────────


@app.get("/api/fillgap")
def fillgap_overview(language: str | None = None) -> dict:
    """The pages there are in the app's language, and the steps passed on each."""
    from code_coach.fillgap import store

    return store.overview(_viewing_language(language))


@app.post("/api/fillgap/{action}")
def fillgap_action(action: str, body: FillGapRequest) -> dict:
    """`round`: a program with gaps. `piece`: a hint for one gap, or the piece itself. `check`: run what was typed."""
    from code_coach.fillgap import store

    if action not in ("round", "piece", "check"):
        raise HTTPException(status_code=404, detail="No such action")
    try:
        r = store.find(_viewing_language(body.language), body.page, body.step, body.turn)
        if action == "round":
            return r.payload()
        if action == "piece":
            return r.piece(body.gap, body.typed, body.show)
        return r.check(body.typed, body.helped)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None


# ── Web Lab (code_coach/weblab) ──────────────────────────────


def _weblab_or_404(challenge_id: str):
    from code_coach.weblab import BY_ID

    if challenge_id not in BY_ID:
        raise HTTPException(status_code=404, detail=f"Unknown challenge {challenge_id}")
    return BY_ID[challenge_id]


@app.get("/api/weblab")
def weblab_overview() -> dict:
    """Every challenge (no flags), what is solved, the hints shown, and whether the lab site is up."""
    from code_coach import weblab

    return weblab.overview()


@app.post("/api/weblab/start")
def weblab_start() -> dict:
    """Start the lab site (127.0.0.1 only) unless it already runs. Says where it is."""
    from code_coach import weblab

    return weblab.ensure_running()


@app.post("/api/weblab/hint")
def weblab_hint(body: WebLabHintRequest) -> dict:
    """Show one more hint for a challenge (kept, so it stays shown)."""
    from code_coach import weblab

    _weblab_or_404(body.id)
    return weblab.reveal_hint(body.id)


@app.post("/api/weblab/flag")
def weblab_flag(body: WebLabFlagRequest) -> dict:
    """Check a flag. Right: solved, and the why / fix / on-HackerOne notes come back."""
    from code_coach import weblab

    _weblab_or_404(body.id)
    return weblab.submit_flag(body.id, (body.flag or "")[:200])


@app.post("/api/weblab/reset-site")
def weblab_reset_site() -> dict:
    """Put the shop back as it started (posted reviews go). Progress is untouched."""
    from code_coach import weblab

    return {"ok": weblab.reset_site()}


# ── SQL case files ───────────────────────────────────────────


def _case_or_404(case_id: str):
    from code_coach.casefiles import case

    found = case(case_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown case {case_id}")
    return found


def _step_or_404(found, step: int):
    if not 0 <= step < len(found.steps):
        raise HTTPException(status_code=404, detail=f"No step {step + 1}")
    return found.steps[step]


@app.get("/api/cases")
def case_list() -> dict:
    """Every case: story, tables and questions. No answers, no queries."""
    from code_coach.casefiles import cases, tables

    saved = _store.load()
    counts, last = saved.case_counts(), saved.case_last()
    return {
        "cases": [
            {
                "id": c.id,
                "title": c.title,
                "level": c.level,
                "story": c.story,
                "tables": tables(c),
                "steps": [{"question": s.question, "hint": s.hint} for s in c.steps],
                "done": counts.get(c.id, 0),
                "last": last.get(c.id, ""),
            }
            for c in cases()
        ]
    }


@app.post("/api/cases/query", response_model=CaseQueryResponse)
def case_query(body: CaseQueryRequest) -> CaseQueryResponse:
    """Any query against the case's own tables, rolled back afterwards."""
    from code_coach.casefiles import run_query

    out, err, _ = run_query(_case_or_404(body.case_id), body.sql)
    return CaseQueryResponse(out=out, err=err)


@app.post("/api/cases/answer", response_model=CaseAnswerResponse)
def case_answer(body: CaseAnswerRequest) -> CaseAnswerResponse:
    """One step's answer. The case counts as done when its last step is right."""
    from code_coach.casefiles import same

    found = _case_or_404(body.case_id)
    step = _step_or_404(found, body.step)
    if not same(body.answer, step.answer):
        return CaseAnswerResponse(right=False)
    last_step = body.step == len(found.steps) - 1
    done = 0
    if last_step:
        progress = _store.load()
        done = progress.record_case(found.id)
        _store.save(progress)
    return CaseAnswerResponse(
        right=True,
        lesson=step.lesson,
        ending=found.ending if last_step else "",
        done=done,
    )


@app.get("/api/cases/reveal")
def case_reveal(case_id: str = "", step: int = 0) -> dict:
    """A query that finds the step's answer, asked for rather than shipped."""
    found = _case_or_404(case_id)
    return {"query": _step_or_404(found, step).reference}


# ── Tickets ──────────────────────────────────────────────────


def _ticket_or_404(project_id: str, ticket_id: str):
    from code_coach.tickets import project, ticket

    found_project = project(project_id)
    found = ticket(project_id, ticket_id)
    if found_project is None or found is None:
        raise HTTPException(status_code=404, detail=f"Unknown ticket {project_id}/{ticket_id}")
    return found_project, found


@app.get("/api/tickets")
def ticket_list() -> dict:
    """Every project and its tickets. No model answers."""
    from code_coach.tickets import projects

    saved = _store.load()
    counts, last = saved.ticket_counts(), saved.ticket_last()
    return {
        "projects": [
            {
                "id": p.id,
                "title": p.title,
                "language": p.language,
                "story": p.story,
                "tickets": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "kind": t.kind,
                        "report": t.report,
                        "start": t.start,
                        "hint": t.hint,
                        "new": list(t.new),
                        "checks": [c.name for c in t.checks],
                        "done": counts.get(t.id, 0),
                        "last": last.get(t.id, ""),
                    }
                    for t in p.tickets
                ],
            }
            for p in projects()
        ]
    }


@app.post("/api/tickets/check", response_model=TicketCheckResponse)
def ticket_check(body: TicketCheckRequest) -> TicketCheckResponse:
    """The whole file against what the ticket asks and what must keep working."""
    from code_coach.tickets import run_ticket

    found_project, found = _ticket_or_404(body.project_id, body.ticket_id)
    outcome = run_ticket(found_project, found, body.code)
    done = 0
    if outcome["passed"]:
        progress = _store.load()
        done = progress.record_ticket(found.id)
        _store.save(progress)
    return TicketCheckResponse(
        **outcome, lesson=found.lesson if outcome["passed"] else "", done=done)


@app.get("/api/tickets/answer")
def ticket_answer(project_id: str = "", ticket_id: str = "") -> dict:
    """The model file for one ticket, asked for rather than shipped."""
    _, found = _ticket_or_404(project_id, ticket_id)
    return {"id": found.id, "after": found.after}


@app.get("/api/brain")
def brain_summary(language: str = "python") -> dict:
    """Brain Drills' home: the activities and their bests, the stamps, the code ages (per language)."""
    from code_coach import brain

    if language not in brain.LANGUAGES:
        raise HTTPException(status_code=404, detail=f"Unknown language {language}")
    return brain.summary(language=language)


@app.get("/api/brain/round")
def brain_round(activity: str = "", seed: int | None = None, language: str = "python") -> dict:
    """A fresh round of one activity, answers included - it's a speed drill, checked as you go."""
    from code_coach import brain

    if activity not in brain.ACTIVITIES_BY_ID:
        raise HTTPException(status_code=404, detail=f"Unknown activity {activity}")
    if language not in brain.LANGUAGES:
        raise HTTPException(status_code=404, detail=f"Unknown language {language}")
    if language not in brain.ACTIVITIES_BY_ID[activity].languages:
        raise HTTPException(status_code=404, detail=f"{activity} is not played in {language}")
    return brain.round_payload(activity, seed, language)


@app.get("/api/brain/shuffle")
def brain_shuffle(language: str = "python", groups: str = "", seed: int | None = None) -> dict:
    """A shuffle round: questions from many activities of a language (`groups`: comma-separated home-screen headings,
    blank = all), each item naming the activity it came from."""
    from code_coach import brain

    if language not in brain.LANGUAGES:
        raise HTTPException(status_code=404, detail=f"Unknown language {language}")
    return brain.shuffle_payload(language, [g.strip() for g in groups.split(",")], seed)


@app.post("/api/brain/result")
def brain_result(body: BrainResultRequest) -> dict:
    """Keep a finished round; answers with its code age and whether it beat the best."""
    from code_coach import brain

    if body.activity == brain.SHUFFLE_ID:
        if body.language not in brain.LANGUAGES:
            raise HTTPException(status_code=404, detail=f"Unknown language {body.language}")
        before = brain.summary(language=body.language)["shuffle"]["best"]
        result = brain.record_shuffle(body.seconds, body.errors, body.total, body.activities, body.language)
        best = before is None or (result.age, result.seconds) < (before["age"], before["seconds"])
        return {"age": result.age, "best": best, "round": result.round}

    if body.activity not in brain.ACTIVITIES_BY_ID:
        raise HTTPException(status_code=404, detail=f"Unknown activity {body.activity}")
    if body.language not in brain.LANGUAGES:
        raise HTTPException(status_code=404, detail=f"Unknown language {body.language}")
    if body.language not in brain.ACTIVITIES_BY_ID[body.activity].languages:
        raise HTTPException(status_code=404, detail=f"{body.activity} is not played in {body.language}")
    before = next(a["best"] for a in brain.summary(language=body.language)["activities"] if a["id"] == body.activity)
    result = brain.record(body.activity, body.seconds, body.errors, body.total, body.checkId,
                          language=body.language)
    best = before is None or (result.age, result.seconds) < (before["age"], before["seconds"])
    return {"age": result.age, "best": best, "round": result.round}


@app.post("/api/brain/cleared")
def brain_cleared(body: BrainClearedRequest) -> dict:
    """Every miss of a round was retried until right: the round now counts toward a quest check."""
    from code_coach import brain

    if not brain.clear_round(body.round):
        raise HTTPException(status_code=404, detail="No such round")
    return {"ok": True}


#: The longest snippet "Run it" will start (the drills' own programs are a few hundred characters).
BRAIN_RUN_MAX_CODE = 4000
#: The drill languages "Run it" runs through the Gotchas runner (the others have the tracer).
#: "react" is a React drill (JavaScript, ids rx_): the program is mounted by the runner's React driver.
BRAIN_RUN_LANGUAGES = ("dart", "c", "sql", "typescript", "rust", "react")


@app.post("/api/brain/run")
def brain_run(body: BrainRunRequest) -> dict:
    """"Run it" for a Dart, C, SQL, TypeScript or Rust drill: the snippet, run for real by the Gotchas runner (a bare environment, an
    empty working folder, no input, 5 seconds after the build, 64 KB of output; C is compiled first, SQL goes through
    the runner's SQLite driver, which prints the rows of the last SELECT). Python and JavaScript drills go through
    /api/visualize. The answer has the shape of /api/visualize's (`ok`, `stdout`, `stderr`, `error`) plus the
    runner's `compile_error`, `timed_out` and `seconds`."""
    from code_coach.gotchas.runner import RunnerUnavailable, run_program

    if body.language not in BRAIN_RUN_LANGUAGES:
        raise HTTPException(status_code=400, detail="Run it goes through /api/visualize for Python and JavaScript")
    if not body.code.strip() or len(body.code) > BRAIN_RUN_MAX_CODE:
        raise HTTPException(status_code=400, detail="Send a snippet of up to %d characters" % BRAIN_RUN_MAX_CODE)
    try:
        result = run_program(body.language, body.code)
    except RunnerUnavailable as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    payload = _run_payload(result)
    problem = payload["error"] or ("It ran for too long and was stopped." if result.timed_out else "")
    return {"ok": result.ok, "steps": [], "truncated": False, "call": "", "stderr": payload["error"],
            **payload, "error": problem or None}


# ── Gotchas: an endless feed of trap questions ───────────────────────────


def _gotcha_language(language: str) -> str:
    from code_coach import gotchas

    from code_coach.gotchas import langs, runner

    if language not in gotchas.LANGUAGES:
        raise HTTPException(status_code=400, detail=f"Unknown language {language!r}")
    if language not in gotchas.available_languages():
        lang = langs.get(language)
        if language not in runner.available_languages():
            # Every program is run for real: with no toolchain on this machine there is no quiz to offer.
            raise HTTPException(status_code=400, detail=f"{lang.missing or f'No {lang.name} toolchain is installed'}"
                                                        f", so the {lang.name} quiz is not available on this computer.")
        raise HTTPException(status_code=400, detail=f"The {lang.name} quiz has no cards yet.")
    return language


@app.get("/api/gotchas")
def gotchas_summary(language: str = "python") -> dict:
    """The deck at a glance: total, seen, right, best streak, and today's Daily 5.

    `languages` is which decks this machine can offer, `[{id, name, count, title}]` in display order (a
    language whose toolchain is missing or that has no cards yet is left out); `syntax` is every language's
    colouring rules (keywords, comments, strings) for the browser's colourer."""
    from code_coach import gotchas
    from code_coach.gotchas import langs

    return {**gotchas.STORE.summary(_gotcha_language(language)), "title": gotchas.title(language),
            "languages": gotchas.languages_payload(), "syntax": langs.syntax_payload()}


@app.get("/api/gotchas/next")
def gotchas_next(language: str = "python", exclude: str = "", daily: bool = False, card: str = "") -> dict:
    """One card, answer withheld. `exclude` is a comma-separated list of ids to skip (the ones just seen).

    `card` names one card to serve instead of picking ("Try again" in My traps); an id that is not in the
    language's deck is a 400. It is served exactly like any other card: answer hidden, a normal answer."""
    from code_coach import gotchas

    language = _gotcha_language(language)
    ids = {part for part in exclude.split(",") if part}
    if card:
        try:
            item, why = gotchas.STORE.find(language, card)[0], "trap"
        except gotchas.UnknownCard as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
    else:
        item, why = gotchas.STORE.pick(language, ids, daily=daily)
    return {**gotchas.STORE.present(item), "why_picked": why, "title": gotchas.title(language),
            "summary": gotchas.STORE.summary(language), "languages": gotchas.languages_payload()}


@app.post("/api/gotchas/answer")
def gotchas_answer(body: GotchaAnswerRequest) -> dict:
    """Mark an answer: the right option, the trap and the explanation, and what it did to the stats."""
    from code_coach import gotchas

    try:
        return gotchas.STORE.answer(_gotcha_language(body.language), body.id, body.chosen,
                                    confidence=body.confidence, note=body.note)
    except (gotchas.UnknownCard, gotchas.BadChoice) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@app.get("/api/gotchas/traps")
def gotchas_traps(language: str = "all") -> dict:
    """My traps: the cards answered wrong at least once and not yet mastered (the last two answers right and
    marked Sure), for one language or `all` of the offered ones. Only cards already answered are ever listed, so
    the code, trap and why come with them; unknown language is a 400 like the other routes."""
    from code_coach import gotchas

    languages = gotchas.available_languages() if language == "all" else [_gotcha_language(language)]
    return {"language": language, "traps": gotchas.STORE.traps(languages)}


def _tidy_run(text: str) -> str:
    from code_coach.gotchas.runner import tidy_paths

    return tidy_paths(text)[:2000]


def _run_payload(result) -> dict:
    return {"stdout": result.stdout.rstrip()[:2000], "error": _tidy_run(result.stderr.strip()),
            "seconds": round(result.seconds, 2), "timed_out": result.timed_out,
            "compile_error": result.compile_error}


@app.post("/api/gotchas/run")
def gotchas_run(body: GotchaRunRequest) -> dict:
    """Run a card's program in the real interpreter - the 'Run it' button, shown after answering."""
    from code_coach import gotchas
    from code_coach.gotchas.runner import RunnerUnavailable, run_program

    language = _gotcha_language(body.language)
    try:
        item, _ = gotchas.STORE.find(language, body.id)
    except gotchas.UnknownCard as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    try:
        return _run_payload(run_program(language, item.code))
    except RunnerUnavailable as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


def _gotcha_user_card(item) -> dict:
    return {"id": item.id, "language": item.language, "code": item.code, "added": item.added,
            "options": len(item.options), "answer": item.answer}


def _gotcha_build(body: GotchaUserRequest):
    from code_coach.gotchas import user

    language = _gotcha_language(body.language)
    try:
        built = user.build(language, body.code, body.options, body.guess)
    except user.CardRefused as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    return language, built


@app.get("/api/gotchas/user")
def gotchas_user_list(language: str = "") -> dict:
    """The cards the user added (all languages when none is named). Answers are included: they are theirs."""
    from code_coach import gotchas

    if language:
        _gotcha_language(language)
    return {"cards": [_gotcha_user_card(it) for it in gotchas.STORE.my_cards(language or None)]}


@app.post("/api/gotchas/user/preview")
def gotchas_user_preview(body: GotchaUserRequest) -> dict:
    """Run the pasted code and show the card it would become, without saving anything."""
    language, built = _gotcha_build(body)
    return {"saved": False, "output": built.stdout, "raises": built.raises, "matched": built.matched,
            "notes": built.notes, "options": [built.answer, *built.wrong], "answer": built.answer}


@app.post("/api/gotchas/user")
def gotchas_user_add(body: GotchaUserRequest) -> dict:
    """Run the pasted code for real and keep it as a card; the real output is the right answer."""
    from code_coach import gotchas
    from code_coach.gotchas import user

    language, built = _gotcha_build(body)
    try:
        item = gotchas.STORE.add_card(
            language, user.check_code(body.code), built.answer, built.wrong, built.raises,
            "Added by you", user.why_text(built.answer, built.raises, body.why))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    return {"saved": True, "id": item.id, "output": built.stdout, "raises": built.raises,
            "matched": built.matched, "notes": built.notes, "options": [built.answer, *built.wrong],
            "answer": built.answer, "summary": gotchas.STORE.summary(language)}


@app.delete("/api/gotchas/user/{item_id}")
def gotchas_user_delete(item_id: str, language: str = "python") -> dict:
    """Delete one of the user's own cards (a built-in card is not theirs to delete: 400)."""
    from code_coach import gotchas

    language = _gotcha_language(language)
    if not gotchas.STORE.delete_card(language, item_id):
        raise HTTPException(status_code=400, detail=f"No card of yours called {item_id!r}")
    return {"deleted": item_id, "summary": gotchas.STORE.summary(language)}


# ── Momentum: XP, streak, quests and the chest, across every mode ───────


@app.get("/api/momentum")
def momentum_summary() -> dict:
    """Where you stand today: level, streak, quests, chest, the last 14 days."""
    from code_coach import momentum

    try:
        return momentum.summary()
    except Exception:  # a broken save file must not stop the app
        logging.getLogger(__name__).exception("momentum summary failed")
        return {"ok": False}


@app.post("/api/momentum/award")
def momentum_award(body: MomentumAwardRequest) -> dict:
    """Pay out one success (a kind and a key; the server knows what it is worth)."""
    from code_coach import momentum

    try:
        return momentum.award(body.kind, body.key)
    except momentum.UnknownKind:
        raise HTTPException(status_code=400, detail=f"Unknown kind {body.kind!r}") from None


@app.post("/api/momentum/chest")
def momentum_chest() -> dict:
    """Open today's chest, once a day, when all three quests are done."""
    from code_coach import momentum

    return momentum.claim_chest()


@app.get("/api/canvas")
def canvas_list() -> dict:
    """Every Canvas step, the harness the preview loads, and how often each passed.

    The solutions stay here: the answer is asked for, like a ticket's.
    """
    from code_coach.canvas import harness_source, steps
    from code_coach.canvas.dom import source_html

    counts = _store.load().canvas_counts()
    return {
        "harness": harness_source(),
        "steps": [
            {
                "id": s.id,
                "track": s.track,
                "kind": s.kind,
                "language": s.language,
                "title": s.title,
                "teaches": s.teaches,
                "goal": s.goal,
                "starter": s.starter,
                "hint": s.hint,
                "world": s.world,
                # A page step's index.html and style.css, to read beside app.js.
                "page": source_html(s) if s.kind == "dom" else "",
                "css": s.css,
                "checked": bool(s.check),
                "done": counts.get(s.id, 0),
            }
            for s in steps()
        ],
    }


@app.get("/api/canvas/answer")
def canvas_answer(step_id: str = "") -> dict:
    """One step's finished program, when you ask to see it."""
    from code_coach.canvas import step

    found = step(step_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown step {step_id}")
    return {"id": found.id, "solution": found.solution}


@app.post("/api/canvas/check", response_model=CanvasCheckResponse)
def canvas_check(body: CanvasCheckRequest) -> CanvasCheckResponse:
    """Play the program in node and run the step's check against it."""
    from code_coach.canvas import check_step, step

    found = step(body.step_id)
    if found is not None and found.kind == "dom":
        raise HTTPException(
            status_code=400,
            detail=f"{body.step_id} is checked in the browser: ask /api/canvas/page for its check page",
        )
    result = check_step(body.step_id, body.code)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Unknown step {body.step_id}")
    done = 0
    if result.passed:
        progress = _store.load()
        done = progress.record_canvas(body.step_id)
        _store.save(progress)
    return CanvasCheckResponse(passed=result.passed, message=result.message, done=done)


def _page_step(step_id: str):
    """A To-do step, or the reason there isn't one."""
    from code_coach.canvas import step

    found = step(step_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown step {step_id}")
    if found.kind != "dom":
        raise HTTPException(status_code=400, detail=f"{step_id} is drawn on a canvas, not a page")
    return found


@app.post("/api/canvas/page")
def canvas_page(body: CanvasPageRequest) -> dict:
    """The page a To-do step runs on, built around the code sent.

    'play' is the preview, starting from the localStorage it had; 'check'
    is the hidden page that plays the step's check and posts the verdict.
    A page step is checked in the browser rather than here - a check needs
    a real DOM (canvas/dom.py says why) - so building its page is all the
    server does for it.
    """
    from code_coach.canvas.dom import page

    found = _page_step(body.step_id)
    return {"page": page(found, body.code, mode=body.mode, storage=body.storage)}


@app.post("/api/canvas/passed", response_model=CanvasCheckResponse)
def canvas_passed(body: CanvasPassedRequest) -> CanvasCheckResponse:
    """Count a pass the browser saw, for a step checked in the browser."""
    found = _page_step(body.step_id)
    if not found.check:
        raise HTTPException(status_code=400, detail=f"{body.step_id} has no check to pass")
    progress = _store.load()
    done = progress.record_canvas(body.step_id)
    _store.save(progress)
    return CanvasCheckResponse(passed=True, message="", done=done)


def _py_session_gone(session: str) -> HTTPException:
    return HTTPException(
        status_code=404,
        detail=f"No game session {session!r}: it was stopped, replaced by a newer one, or idle too long. Press Run.",
    )


@app.post("/api/pycanvas/start")
def pycanvas_start(body: PyCanvasStartRequest) -> dict:
    """Run a Python Canvas step's program in a child process; draw its first calls.

    {session, calls, logs, error}. Each call is [name, args, fill_style,
    stroke_style, state]. The session is "" when the program failed to start
    (a syntax error, a crash, an endless loop): the error says why and there
    is nothing to step. See canvas/pyharness/.
    """
    from code_coach.canvas import step
    from code_coach.canvas.pyharness.session import REGISTRY

    found = step(body.step_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown step {body.step_id}")
    if found.language != "python":
        raise HTTPException(status_code=400, detail=f"{body.step_id} is not a Python step")
    return REGISTRY.start(body.step_id, body.code)


@app.post("/api/pycanvas/step")
def pycanvas_step(body: PyCanvasStepRequest) -> dict:
    """Run the next frame(s) of a session. {calls, logs, error}."""
    from code_coach.canvas.pyharness.session import REGISTRY, Unknown

    try:
        return REGISTRY.step(
            body.session, body.frames, body.dt, body.keys,
            [e.model_dump() for e in body.events],
        )
    except Unknown:
        raise _py_session_gone(body.session) from None


@app.post("/api/pycanvas/stop")
def pycanvas_stop(body: PyCanvasStopRequest) -> dict:
    """End a session: its process is stopped and its folder deleted."""
    from code_coach.canvas.pyharness.session import REGISTRY, Unknown

    try:
        REGISTRY.stop(body.session)
    except Unknown:
        raise _py_session_gone(body.session) from None
    return {"ok": True}


def _web_session_gone(session: str) -> HTTPException:
    return HTTPException(
        status_code=404,
        detail=f"No web session {session!r}: it was stopped, replaced by a newer one, or idle too long. Press Run.",
    )


@app.post("/api/pyweb/start")
def pyweb_start(body: PyWebStartRequest) -> dict:
    """Run a Web (Python) step's app in a child process that serves it on 127.0.0.1.

    {session, error, logs, host, port, routes}. The session is "" when the app
    failed to start (a syntax error, a crash, an endless loop): the error says
    why. See canvas/pyweb/.
    """
    from code_coach.canvas import step
    from code_coach.canvas.pyweb.session import REGISTRY

    found = step(body.step_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown step {body.step_id}")
    if found.kind != "web":
        raise HTTPException(status_code=400, detail=f"{body.step_id} is not a web step")
    return REGISTRY.start(body.step_id, body.code)


@app.post("/api/pyweb/request")
def pyweb_request(body: PyWebRequestRequest) -> dict:
    """Make one request to a running app; its real answer (redirects are not followed).

    {status, reason, headers: [[name, value]], body, binary (body is base64),
    truncated, seconds, logs, error}. The server process makes the request
    (http.client, 127.0.0.1 only; at most 1 MB back and 5 seconds).
    """
    from code_coach.canvas.pyweb.session import REGISTRY, Unknown

    if not body.path.startswith("/"):
        raise HTTPException(status_code=400, detail="The path must start with /")
    try:
        return REGISTRY.request(body.session, body.method, body.path, body.headers, body.body)
    except Unknown:
        raise _web_session_gone(body.session) from None


@app.post("/api/pyweb/stop")
def pyweb_stop(body: PyWebStopRequest) -> dict:
    """End a session: its process is stopped and its folder deleted."""
    from code_coach.canvas.pyweb.session import REGISTRY, Unknown

    try:
        REGISTRY.stop(body.session)
    except Unknown:
        raise _web_session_gone(body.session) from None
    return {"ok": True}


@app.get("/api/flutter")
def flutter_list() -> dict:
    """Every Flutter question, with the choices and without the answer."""
    from code_coach.flutter import families, questions

    saved = _store.load()
    counts, last = saved.flutter_counts(), saved.flutter_last()
    return {
        "families": [
            {
                "name": family,
                "questions": [
                    {
                        "id": q.id,
                        "name": q.name,
                        "family": q.family,
                        "level": q.level,
                        "code": q.code,
                        "question": q.question,
                        "choices": list(q.choices),
                        "done": counts.get(q.id, 0),
                        "last": last.get(q.id, ""),
                    }
                    for q in questions(family)
                ],
            }
            for family in families()
        ]
    }


@app.post("/api/flutter/check", response_model=FlutterCheckResponse)
def flutter_check(body: FlutterCheckRequest) -> FlutterCheckResponse:
    """Compare the pick with the answer Flutter's own tests hold it to."""
    from code_coach.flutter import question

    found = question(body.question_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown question {body.question_id}")
    passed = body.answer.strip() == found.answer
    done = 0
    if passed:
        progress = _store.load()
        done = progress.record_flutter(found.id)
        _store.save(progress)
    return FlutterCheckResponse(
        passed=passed, done=done, expect=found.answer, answer=body.answer, why=found.why,
    )


@app.get("/api/react")
def react_list() -> dict:
    """Every React question, with the choices and without the answer."""
    from code_coach.react import families, questions

    saved = _store.load()
    counts, last = saved.react_counts(), saved.react_last()
    return {
        "families": [
            {
                "name": family,
                "questions": [
                    {
                        "id": q.id,
                        "name": q.name,
                        "family": q.family,
                        "level": q.level,
                        "code": q.code,
                        "question": q.question,
                        "choices": list(q.choices),
                        "done": counts.get(q.id, 0),
                        "last": last.get(q.id, ""),
                    }
                    for q in questions(family)
                ],
            }
            for family in families()
        ]
    }


@app.post("/api/react/check", response_model=FlutterCheckResponse)
def react_check(body: FlutterCheckRequest) -> FlutterCheckResponse:
    """Compare the pick with the answer real React is held to (same shapes as Flutter's)."""
    from code_coach.react import question

    found = question(body.question_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Unknown question {body.question_id}")
    passed = body.answer.strip() == found.answer
    done = 0
    if passed:
        progress = _store.load()
        done = progress.record_react(found.id)
        _store.save(progress)
    return FlutterCheckResponse(
        passed=passed, done=done, expect=found.answer, answer=body.answer, why=found.why,
    )


@app.get("/api/trace")
def trace_list() -> dict:
    """Every moment, with the question and without the answer.

    The program, the question and the choices are what you are given.
    The value and the explanation are what you are working out, so
    neither is here.
    """
    from code_coach.trace import trace_families, traces

    saved = _store.load()
    counts, last = saved.trace_counts(), saved.trace_last()
    return {
        "families": [
            {
                "name": family,
                "traces": [
                    {
                        "id": t.id,
                        "name": t.name,
                        "code": t.code,
                        "question": t.question,
                        "at_line": t.at_line,
                        "occurrence": t.occurrence,
                        "variable": t.variable,
                        "language": t.language,
                        "choices": list(t.choices),
                        "done": counts.get(t.id, 0),
                        "last": last.get(t.id, ""),
                        "level": t.level,
                    }
                    for t in traces(family)
                ],
            }
            for family in trace_families()
        ]
    }


@app.post("/api/trace/check", response_model=TraceCheckResponse)
def trace_check(body: TraceCheckRequest) -> TraceCheckResponse:
    """Compare the guess with what the tracer reports at that moment."""
    from code_coach.trace import one_trace

    found = one_trace(body.trace_id)
    if found is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown moment {body.trace_id}"
        )
    passed = body.answer.strip() == found.expect
    done = 0
    if passed:
        progress = _store.load()
        done = progress.record_trace(found.id)
        _store.save(progress)
    return TraceCheckResponse(
        passed=passed,
        done=done,
        expect=found.expect,
        answer=body.answer,
        why=found.why,
    )


@app.get("/api/session/history")
def session_history(refresh_days: int = 7) -> dict:
    """What has been done, what has not, and what is due for a refresh.

    The gap is one of a few fixed choices, so a stray query string cannot
    turn it into something meaningless like a negative number of days.
    """
    from code_coach.session import REFRESH_CHOICES, history

    days = refresh_days if refresh_days in REFRESH_CHOICES else 7
    return {**history(_store.load(), days), "choices": list(REFRESH_CHOICES)}


@app.get("/api/session")
def session_queue(size: int = 20) -> dict:
    """The next things to do, across every practice at once.

    No answers here — it is a list of what to open, and opening it is
    what serves the question. Size is capped so a stray query string
    cannot ask for the whole app in one response.
    """
    from code_coach.session import SOURCES, queue

    saved = _store.load()
    wanted = max(1, min(int(size), 60))
    return {
        "size": wanted,
        "practices": [
            {"key": s.key, "label": s.label} for s in SOURCES
        ],
        "items": queue(saved, wanted),
    }
