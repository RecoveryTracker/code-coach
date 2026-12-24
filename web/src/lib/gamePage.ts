/**
 * The page a canvas game runs in: the preview's (with the harness, sandboxed), and one that stands on its own.
 * Used by Canvas and by Your game.
 */

/** A script's text cannot hold its own closing tag. */
const safe = (s: string) => s.replace(/<\/script/gi, "<\\/script");

const STYLE =
  "html,body{margin:0;height:100%;background:#0b0e14;overflow:hidden}"
  + "body{display:flex;align-items:center;justify-content:center}";

/**
 * The preview document: the canvas, the harness, then your code in a script
 * of its own. Your code's first line is `start`, so an error the browser
 * reports against the whole document can be given back as your line number.
 */
export function previewPage(harness: string, code: string, world = "", focus = true): string {
  const before = (start: number) =>
    "<!doctype html><html><head><meta charset=\"utf-8\"><style>"
    + STYLE
    + "canvas{display:block;max-width:100%;max-height:100%;outline:none}"
    + "</style></head><body>"
    + "<canvas width=\"480\" height=\"320\" tabindex=\"0\"></canvas>\n"
    + `<script>${safe(harness)}</script>\n`
    + `<script>__cc.boot('play', ${start});`
    + (focus ? "document.querySelector('canvas').focus();" : "")
    + "</script>\n"
    // A track's game, when you program it rather than write it.
    + (world ? `<script>${safe(world)}</script>\n` : "")
    + "<script>\n";
  // Line numbers do not depend on the number written in, so measure once.
  const start = before(0).split("\n").length;
  return before(start) + safe(code) + "\n</script></body></html>";
}

/** The game as one web page that needs nothing else: open it, or give it to a friend. */
export function gameFile(name: string, code: string): string {
  const title = name.replace(/&/g, "&amp;").replace(/</g, "&lt;");
  return "<!doctype html>\n<html>\n<head>\n<meta charset=\"utf-8\">\n"
    + `<title>${title}</title>\n<style>${STYLE}canvas{width:min(100vw,150vh);image-rendering:auto}</style>\n`
    + "</head>\n<body>\n<canvas width=\"480\" height=\"320\"></canvas>\n<script>\n"
    + safe(code) + "\n</script>\n</body>\n</html>\n";
}

/** A file name for it: letters, digits and dashes. */
export function fileName(name: string): string {
  const plain = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  return `${plain || "my-game"}.html`;
}
