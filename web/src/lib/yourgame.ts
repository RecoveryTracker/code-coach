/**
 * Your game: the screen's types and pure rules (YourGame.tsx). Tested in node by tests/test_yourgame_ui.py.
 */

export interface GameEdit {
  how: "after" | "before" | "instead";
  line: string;
  code: string;
}

export interface GameCard {
  id: string;
  title: string;
  level: number;
  teaches: string;
  goal: string;
  /** "" until asked for. */
  hint: string;
  /** Empty until asked for a second time. */
  edits: GameEdit[];
}

export interface GameStarter {
  id: string;
  name: string;
  blurb: string;
  controls: string;
  code: string;
  /** What you called your game from this starter; "" when you have none. */
  mine: string;
  mods: number;
  stage: string;
  cards: number;
}

export interface MyGame {
  starter: string;
  name: string;
  code: string;
  controls: string;
  names: string[];
  stage: string;
  to_next: number;
  mods: { id: string; title: string; day: string }[];
  hand: GameCard[];
  more_cards: boolean;
  versions: { n: number; title: string; day: string }[];
}

export interface YourGameState {
  current: string;
  game: MyGame | null;
  starters: GameStarter[];
}

export interface GameVerdict {
  passed: boolean;
  message: string;
  new: boolean;
  pays: boolean;
  state: YourGameState;
}

const count = (n: number, thing: string) => `${n} ${thing}${n === 1 ? "" : "s"}`;

/** Under the game's name: how grown it is and what is next. */
export function growthLine(g: MyGame): string {
  const made = g.mods.length ? count(g.mods.length, "mod") : "No mods yet";
  return g.to_next ? `${made}. ${g.to_next} more and it grows.` : `${made}. Fully grown, and still yours to change.`;
}

/** The card's level as filled and empty dots. */
export function levelDots(level: number): string {
  return "●".repeat(level) + "○".repeat(Math.max(0, 3 - level));
}

export function levelWords(level: number): string {
  return ["", "Quick", "Takes a few lines", "A real build"][level] ?? "";
}

/** What to do with an edit, over its code. */
export function editWords(e: GameEdit): string {
  return e.how === "instead" ? "Change this line:" : e.how === "after" ? "Add this after:" : "Add this before:";
}

/** The card's help button; "" when there is nothing left to show. */
export function helpLabel(c: GameCard): string {
  return !c.hint ? "Hint" : c.edits.length ? "" : "Show me one way";
}

/** The card that stays chosen when the hand changes: the same one if it is still there. */
export function keepChosen(hand: readonly GameCard[], chosen: string): string {
  return hand.some((c) => c.id === chosen) ? chosen : "";
}

/** An error in words: the server's own sentence when it sent one ({"detail": "..."}). */
export function errorWords(message: string): string {
  try {
    const detail = (JSON.parse(message) as { detail?: unknown }).detail;
    return typeof detail === "string" ? detail : message;
  } catch {
    return message;
  }
}

/** What a finished mod says; `before` is the stage the game was in. */
export function doneLine(title: string, before: string, g: MyGame): string {
  return g.stage === before ? `${title} is in your game.` : `${title} is in, and your game grew: it's ${g.stage} now.`;
}
