"""Bash workbook shapes: one per page, because a Bash page is about one command or one piece of punctuation.

Bash shares no pages with the other languages. Its programs are mostly other programs - `sort`, `grep`, `awk` - run on
files, so its exercises are about the practice folder (`code_coach/bashbox/practice`), which every script starts in.

An exercise carries its reference script (`code`) and what it must print (`expect`). `content_bash.py` works `expect`
out in Python from the same files; the tests then run every script inside the box and compare the two.
"""

from __future__ import annotations

from typing import NamedTuple

from code_coach.workbook.emit import Shape

LANGUAGES: tuple[str, ...] = ("bash",)

SHAPES: tuple[Shape, ...] = (
    Shape("sh_echo", "printing text"),
    Shape("sh_var", "keeping a value in a variable"),
    Shape("sh_math", "arithmetic with $(( ))"),
    Shape("sh_ls", "listing files and matching their names"),
    Shape("sh_head", "the first and last lines of a file"),
    Shape("sh_grep", "finding the lines that match"),
    Shape("sh_wc", "counting lines, words and characters"),
    Shape("sh_sort", "sorting, and dropping repeats"),
    Shape("sh_files", "making, copying, moving and deleting files"),
    Shape("sh_redirect", "sending output into files"),
    Shape("sh_cut", "taking columns out of lines"),
    Shape("sh_subst", "using one command's output inside another"),
    Shape("sh_if", "deciding with if and [[ ]]"),
    Shape("sh_for", "repeating with for"),
    Shape("sh_while", "repeating with while, and reading lines"),
    Shape("sh_param", "trimming and changing text with ${ }"),
    Shape("sh_case", "choosing between patterns with case"),
    Shape("sh_func", "functions and their arguments"),
    Shape("sh_array", "arrays, and names mapped to values"),
    Shape("sh_sed", "editing text with sed"),
    Shape("sh_awk", "columns and sums with awk"),
    Shape("sh_find", "finding files, and safely handling their names"),
    Shape("sh_exit", "exit statuses, && and ||"),
    Shape("sh_regex", "regular expressions with =~ and grep -E"),
    Shape("sh_report", "whole pipelines that answer a question"),
)

SHAPE_IDS: tuple[str, ...] = tuple(s.id for s in SHAPES)


def handles(shape: str) -> bool:
    return shape in SHAPE_IDS


def solution(language: str, shape: str, args: dict) -> str | None:
    return args["code"] if language in LANGUAGES else None


def expected_output(shape: str, args: dict, value) -> str:
    return args["expect"]


class Cost(NamedTuple):
    label: str
    note: str


_CONSTANT = Cost("O(1)", "Constant. Nothing here grows: the same few steps whatever the values are. Starting a separate "
                 "program is the expensive part of a script, and built-in things like this start none.")
_LINEAR = Cost("O(n)", "Linear, where n is the number of lines. The file is read once from top to bottom, so ten times "
               "the lines is ten times the work, and memory stays small because only one line is held at a time.")
_SORTING = Cost("O(n log n)", "Sorting, where n is the number of lines: a bit more than ten times the work for ten times "
                "the lines. It is also the one step in a pipeline that has to see every line before it can print the "
                "first one.")
_PER_ITEM = Cost("O(n)", "Linear in the number of things looped over. In Bash the size of each step matters more than the "
                 "count: a loop that starts a program every time round is hundreds of times slower than one program "
                 "reading everything at once.")
_FILES = Cost("O(n)", "Linear in the number of files. Moving a file within one disk only changes its name, so it takes the "
              "same time at any size; copying has to read and write every byte.")

_NOTES: dict[str, Cost] = {
    **dict.fromkeys(("sh_echo", "sh_var", "sh_math", "sh_if", "sh_param", "sh_case", "sh_exit", "sh_func"), _CONSTANT),
    **dict.fromkeys(("sh_head", "sh_grep", "sh_wc", "sh_redirect", "sh_cut", "sh_subst", "sh_sed", "sh_awk", "sh_regex"),
                    _LINEAR),
    **dict.fromkeys(("sh_sort", "sh_report"), _SORTING),
    **dict.fromkeys(("sh_for", "sh_while", "sh_array"), _PER_ITEM),
    **dict.fromkeys(("sh_ls", "sh_files", "sh_find"), _FILES),
}


def for_shape(shape: str) -> Cost | None:
    return _NOTES.get(shape)
