/**
 * The typing trainer's one Drill menu (2026-12-11).
 *
 * It used to be two dropdowns, Keys and Drill, and the Keys one opened on
 * Home Row / Top Row / Bottom Row - beginner material the user never picks,
 * while code in the language they were working in had no plain way in. The
 * user: "If I'm in Python, the typing drill should be in Python ... I don't
 * see any reason to have the keys dropdown. Maybe Drill would have one called
 * Code." The rows stay (some people start there) but under Keyboard basics.
 *
 * So there is one menu of choices, in three groups:
 *   Code             - lines of the APP's language (follows the top-bar picker)
 *   Words            - English: common words, the one-minute test, ...
 *   Keyboard basics  - one entry per key section; the style of drill is then a
 *                      second, smaller menu (only shown for these)
 *
 * Pure functions only; tests/test_typing_menu.py runs them in node.
 */

export type MenuGroup = "Code" | "Words" | "Keyboard basics";

export type MenuChoice = {
  /** "code:<mode>", "words:<mode>" or "keys:<section>". */
  id: string;
  label: string;
  group: MenuGroup;
  section: string;
  /** For a keys choice, the style chosen separately; "" here. */
  mode: string;
};

type ThemeLike = { id: string; has_blocks?: boolean; has_passages?: boolean };
type ModeLike = { id: string };
type SectionLike = { id: string; name: string; modes: ModeLike[] };

/** The modes that make sense on lines of code, in menu order. */
export const CODE_MODES: [string, string][] = [
  ["random", "Code"],
  ["blocks", "Whole functions"],
  ["reps", "Same shape, over and over"],
  ["speed", "Long passages"],
  ["perfect", "No mistakes"],
  ["teach", "Learn and type"],
];

/** English, typed on the letters section. */
export const WORD_MODES: [string, string][] = [
  ["common", "Common words"],
  ["timed", "One-minute test"],
  ["words", "Word lists"],
  ["speed", "Passages"],
  ["chain", "Word chain"],
  ["define", "Guess the word"],
];

/** Styles that belong to code or English, never offered as a key style. */
const NOT_KEY_STYLES = new Set(["blocks", "reps", "teach", "common", "timed", "chain", "define"]);

/** Key sections in menu order, with the names shown. "code" is not one: it is the Code group. */
export const KEY_SECTIONS: [string, string][] = [
  ["home", "Home row"],
  ["top", "Top row"],
  ["bottom", "Bottom row"],
  ["letters", "All letters"],
  ["numbers", "Numbers"],
  ["symbols", "Symbols"],
  ["coding", "Code symbols"],
  ["everything", "Whole keyboard"],
];

/**
 * The typing themes that hold a language's code, best first. The server
 * blends at most 6 parts, so no list is longer. A language not listed here
 * tries "<id>code".
 */
export const CODE_THEMES: Record<string, string[]> = {
  python: ["pycode", "pyalgo", "pyclass", "pydata", "pyscript", "pygame"],
  javascript: ["jscode", "jsalgo", "jsgame", "jsnode", "jscooking", "jsmusic"],
  typescript: ["tscode", "tsalgo"],
  dart: ["dartcode", "dartalgo", "dartclass"],
  sql: ["sqlcode", "sqlquery"],
  postgresql: ["postgresqlcode", "sqlquery"],
  c: ["ccode", "calgo"],
  cpp: ["cppcode"],
  rust: ["rustcode", "rustalgo"],
  ruby: ["rubycode", "railscode"],
};

export const LANGUAGE_NAMES: Record<string, string> = {
  python: "Python",
  javascript: "JavaScript",
  typescript: "TypeScript",
  dart: "Dart",
  sql: "SQL",
  postgresql: "PostgreSQL",
  c: "C",
  cpp: "C++",
  rust: "Rust",
  go: "Go",
  php: "PHP",
  lua: "Lua",
  ruby: "Ruby",
  zig: "Zig",
  java: "Java",
  csharp: "C#",
  kotlin: "Kotlin",
  swift: "Swift",
  lisp: "Lisp",
  odin: "Odin",
};

/** The language whose code the drill types. The farm's language is Python's syntax. */
export function codeLanguage(appLanguage: string, themes: ThemeLike[]): string {
  const id = appLanguage === "tfwr" ? "python" : appLanguage;
  return languageThemes(id, themes).length ? id : "python";
}

function languageThemes(language: string, themes: ThemeLike[]): ThemeLike[] {
  const byId = new Map(themes.map((t) => [t.id, t]));
  const ids = CODE_THEMES[language] ?? [`${language}code`];
  return ids.map((id) => byId.get(id)).filter((t): t is ThemeLike => !!t);
}

/**
 * The theme id to send for a code drill: the language's code themes joined
 * with commas. Whole functions and Same shape need themes with whole
 * functions; teach takes the language id itself. "" when the language has
 * nothing for this mode (the menu does not offer it then).
 */
export function codeTheme(language: string, mode: string, themes: ThemeLike[]): string {
  if (mode === "teach") return language;
  let usable = languageThemes(language, themes);
  if (mode === "blocks" || mode === "reps") usable = usable.filter((t) => t.has_blocks);
  return usable.slice(0, 6).map((t) => t.id).join(",");
}

/** Every choice the menu offers for this language. */
export function menuChoices(
  sections: SectionLike[],
  themes: ThemeLike[],
  language: string,
  teachLanguages: string[],
): MenuChoice[] {
  const out: MenuChoice[] = [];
  const offers = (sectionId: string, mode: string) =>
    sections.some((s) => s.id === sectionId && s.modes.some((m) => m.id === mode));

  for (const [mode, label] of CODE_MODES) {
    if (!offers("code", mode)) continue;
    if (mode === "teach" ? !teachLanguages.includes(language) : !codeTheme(language, mode, themes)) continue;
    out.push({ id: `code:${mode}`, label, group: "Code", section: "code", mode });
  }
  for (const [mode, label] of WORD_MODES) {
    if (!offers("letters", mode)) continue;
    out.push({ id: `words:${mode}`, label, group: "Words", section: "letters", mode });
  }
  for (const [sectionId, label] of KEY_SECTIONS) {
    if (!sections.some((s) => s.id === sectionId)) continue;
    out.push({ id: `keys:${sectionId}`, label, group: "Keyboard basics", section: sectionId, mode: "" });
  }
  return out;
}

/** Which menu entry a (section, mode) pair shows as. */
export function choiceIdFor(section: string, mode: string): string {
  if (section === "code" && CODE_MODES.some(([m]) => m === mode)) return `code:${mode}`;
  if (section === "letters" && WORD_MODES.some(([m]) => m === mode)) return `words:${mode}`;
  // Code-section key games (Whack-a-Key on code keys...) read as Code symbols.
  return `keys:${section === "code" ? "coding" : section}`;
}

/** The styles a key section offers, in the server's order. */
export function keyStyles(section: SectionLike | undefined): string[] {
  return (section?.modes ?? []).map((m) => m.id).filter((id) => !NOT_KEY_STYLES.has(id));
}

/**
 * Where picking a choice lands: section and mode. A keys choice keeps the
 * current style when the new section offers it, else starts on "random".
 */
export function landing(
  choice: MenuChoice,
  sections: SectionLike[],
  currentMode: string,
): { section: string; mode: string } {
  if (choice.group !== "Keyboard basics") return { section: choice.section, mode: choice.mode };
  const styles = keyStyles(sections.find((s) => s.id === choice.section));
  const mode = styles.includes(currentMode) ? currentMode : styles.includes("random") ? "random" : (styles[0] ?? "random");
  return { section: choice.section, mode };
}

/** Whether a drill's theme is chosen by the app language rather than by the text picker. */
export function followsLanguage(section: string, mode: string): boolean {
  return section === "code" && CODE_MODES.some(([m]) => m === mode);
}
