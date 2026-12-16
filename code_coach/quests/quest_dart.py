"""Dart and Flutter: Dart's first programs, modern Dart (null safety, records, sealed classes, async), then widgets."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 50

QUEST = Quest(
    id="dart",
    title="Dart and Flutter",
    goal="Write everyday Dart, then say how a Flutter layout will size itself and when a widget rebuilds.",
    blurb="The first programs in Dart, then lists, maps and functions, then the modern language (null safety, "
          "patterns, records, mixins, futures and streams), then Flutter: layout, state and the common widgets.",
    after="Next: Dart and Flutter's history in Concepts, and the Brain Drills Shuffle in Dart.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, numbers, variables, loops and if - and Dart's null safety from day one.",
            wb("dart", "1-25"),
            brain("dart", "dart_eval", "dart_null", "dart_final", "dart_str"),
        ),
        chapter(
            "Building up: lists, maps, functions",
            "The collections, functions with named parameters, classes and catching errors.",
            wb("dart", "26-56"),
            brain("dart", "dart_lms", "dart_func", "dart_class", "dd_loop", "dd_map", "dd_iter", "dd_sort", "dd_num",
                  "df_try", "df_which"),
        ),
        chapter(
            "Modern Dart",
            "Spreads, patterns, records, sealed classes, mixins and extensions, then futures and streams.",
            wb("dart", "81-90"),
            brain("dart", "dd_spread", "dd_pattern", "dd_regex", "dt_mixin", "dt_extension", "dt_abstract",
                  "dt_generic", "dt_enum", "dt_record", "dt_sealed", "dt_ctor", "df_promote", "df_control",
                  "df_error", "dart_async", "df_await", "df_future", "df_stream"),
            concepts("dart", "dart-semantics"),
        ),
        chapter(
            "Flutter: layout, state and widgets",
            "How constraints size a layout, when setState rebuilds what, and the widgets every app uses.",
            brain("dart", "fl_flex", "fl_padding", "fl_main", "fl_cross", "fl_tight", "fl_stack", "fl_wrap",
                  "fl_overflow", "fs_taps", "fs_builds", "fs_order", "fs_keys", "fs_survive", "fs_notifier",
                  "fs_inherited", "fs_async", "fw_count", "fw_text", "fw_list", "fw_input", "fw_tap", "fw_nav",
                  "fw_theme", "fw_form"),
            of("flutter", "fl-tree-parent", "fl-tree-count", "fl-layout-space-between", "fl-state-no-setstate",
               "fl-life-order", "fl-tree-theme-nearest", "fl-layout-expanded", "fl-state-who-rebuilds",
               "fl-life-did-update", "fl-tree-context-above", "fl-layout-flex", "fl-state-const-child",
               "fl-life-future-builder", "fl-layout-flexible-loose", "fl-state-keys-swap", "fl-life-navigator-stack"),
            concepts("dart", "history-dart-flutter"),
        ),
    ),
)
