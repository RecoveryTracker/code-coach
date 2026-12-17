/**
 * Read React code and say what it does: the HTML it puts in the page, what
 * is logged and when, what a click leaves on screen, what renders again.
 *
 * The Flutter screen with React's words and routes. Every answer is held to
 * React 19 in headless Chrome by tests/test_react_questions.py.
 */

import { checkReact, fetchReact } from "../api";
import { LAST_KEYS } from "../lastKeys";
import FlutterMode, { type ReadCodeSetup } from "./FlutterMode";

const REACT: ReadCodeSetup = {
  title: "React",
  intro:
    "Read the component and say what React does with it — the HTML it "
    + "renders, what state holds after a click, when effects run, what "
    + "renders again. Every answer was checked against React 19.",
  badge: "React",
  load: fetchReact,
  check: checkReact,
  lastKey: LAST_KEYS.react,
  awardPrefix: "react",
};

export default function ReactMode() {
  return <FlutterMode setup={REACT} />;
}
