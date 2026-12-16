"""Front-end web: HTML that means what it says, CSS layout, then JavaScript in the page."""

from code_coach.quests import Quest, chapter, concepts, of, wb

ORDER = 112

QUEST = Quest(
    id="frontend",
    title="Front-end web",
    goal="Build a page with correct HTML and a layout that holds at any width, then make it fetch and react.",
    blurb="The HTML traps (what the parser does to your tags) and typing real markup, then the CSS cascade, the "
          "box model, flexbox and grid, then JavaScript in the browser: events, fetch, async and performance.",
    after="Next: TypeScript from zero, Game programming, and the Canvas To-do track.",
    chapters=(
        chapter(
            "HTML that means what it says",
            "How the parser reads your tags, and forms, lists and tables typed by hand.",
            of("styles", "html-li-autocloses", "html-tag-case", "html-ul-padding", "html-pre-whitespace",
               "html-p-cannot-hold-a-div", "html-implicit-tbody", "html-entities-are-text", "html-bold-weight",
               "html-body-margin", "html-nested-anchor", "html-button-font", "html-foster-parenting",
               "html-h1-in-section", "html-span-is-not-self-closing"),
            of("drills", "drill-skeleton", "drill-headings", "drill-list-and-links", "drill-label-input",
               "drill-select", "drill-textarea", "drill-radios", "drill-checkbox-hint", "drill-table", "drill-figure"),
        ),
        chapter(
            "CSS: the cascade and layout",
            "Which rule wins, the box model, units, flexbox, grid and media queries.",
            of("styles", "css-source-order", "css-color-inherits", "css-id-beats-classes",
               "css-class-beats-two-elements", "css-content-box-on-the-page", "css-border-does-not-inherit",
               "css-flex-one-splits", "css-attribute-is-a-class", "css-content-box-width", "css-border-box-width",
               "css-em-compounds", "css-rem-ignores-the-parent", "css-align-items-stretch", "css-inline-ignores-width",
               "css-important-beats-inline", "css-universal-beats-inheritance", "css-percentage-padding",
               "css-height-percent-auto-parent", "css-absolute-needs-a-positioned-ancestor",
               "css-z-index-needs-position", "css-where-costs-nothing", "css-margin-collapse",
               "css-unitless-line-height", "css-transform-percent-is-self"),
            of("drills", "drill-reset", "drill-flex-row", "drill-grid-columns", "drill-grid-responsive",
               "drill-media-query", "drill-card", "drill-centered-column", "drill-sticky", "drill-custom-properties",
               "drill-focus-visible"),
        ),
        chapter(
            "JavaScript in the page",
            "JSON and URLs, promises and async, the DOM and events, and how browsers render fast.",
            wb("javascript", "js-json", "js-url", "js-async", "js-promise-then", "js-async-await", "js-async-all"),
            concepts("javascript", "js-dom-events", "web-http-fetch-caching", "web-rendering-performance",
                     "js-modules-bundling", "frontend-system-design"),
        ),
    ),
)
