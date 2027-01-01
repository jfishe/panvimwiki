#!/usr/bin/env python3
r"""Delete tag lines from Vimwiki markdown, e.g., ``:tag1:tag2:``.

Plain text prefilter

- Read stdin.
- Delete lines beginning in the first column which only contain tags.
- Keep indented lines, e.g., emoji, ``:smile:``, or wrapped in-line tags.
- Skip fenced code blocks.
- Write filtered result to stdout.

Pandoc discards columns before pandoc filters run, and ``commonmark_x`` parses
tags like ``:computer:`` as emoji. Therefore delete them before pandoc.

Example
_______
.. code:: bash

    printf '# Heading\n:work:computer:\n\n :smile:\n' |
    delete_tag_lines_markdown

.. code:: none

    # Heading

     :smile:

"""

from __future__ import annotations

import re
import sys

from panvimwiki.filter.definition_list_pandoc import FENCE

TAG_LINE = re.compile(r"^:(?:[^\s:]+:)+(?:[ \t]+:(?:[^\s:]+:)+)*\s*$")
"""Line of only Vimwiki tags from the first column, e.g., ``:tag1:tag2:``."""


def delete_tag_lines_markdown(lines: list[str]) -> list[str]:
    """Delete tag lines from Vimwiki markdown.

    Parameters
    ----------
    lines
        Vimwiki markdown lines without line endings.

    Returns
    -------
    list[str]
        Lines without tag lines.

    """
    output: list[str] = []
    fence: str | None = None

    for line in lines:
        match = FENCE.match(line)
        if fence is not None:
            if match is not None and match["fence"].startswith(fence):
                fence = None
        elif match is not None:
            fence = match["fence"]
        elif TAG_LINE.match(line):
            continue
        output.append(line)

    return output


def main():
    """Filter stdio with delete_tag_lines_markdown()."""
    lines = sys.stdin.read().splitlines()
    for line in delete_tag_lines_markdown(lines):
        print(line)


if __name__ == "__main__":
    main()
