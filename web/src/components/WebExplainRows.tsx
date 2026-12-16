import type { CssExplainRow } from "../types";

/** One half of the page (HTML or CSS), a row per tag, text run, rule or declaration. */
export default function ExplainRows({ title, rows }: { title: string; rows: CssExplainRow[] }) {
  return (
    <div>
      <div className="explain-output-title">{title}</div>
      <div className="explain-lines">
        {rows.map((row, i) => (
          <div
            key={i}
            className="explain-row css-explain-row"
            style={{ paddingLeft: 10 + row.depth * 18 }}
          >
            <code className="explain-code" title={row.source}>
              {row.source}
            </code>
            <span className="explain-text">{row.text}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
