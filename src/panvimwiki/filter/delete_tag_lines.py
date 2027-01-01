#!/usr/bin/env python3
"""Remove Vimwiki tag lines, e.g., :tag1:tag2:.

Pandoc filter using panflute
"""

from itertools import groupby

import panflute as pf


def prepare(doc):
    """Pre-filter."""
    doc.tagline = False


def is_tag_row(row) -> bool:
    """Return whether a row of inline elements only contains Vimwiki tags.

    Pandoc's vimwiki reader parses a tag as an empty anchor Span followed by a
    Span of class "tag". Other Spans include emoji and bracketed_spans.
    """
    inlines = [elem for elem in row if not isinstance(elem, pf.Space)]
    anchors, tags = inlines[::2], inlines[1::2]
    return (
        len(tags) > 0
        and len(anchors) == len(tags)
        and all(isinstance(elem, pf.Span) for elem in inlines)
        and all("tag" in tag.classes for tag in tags)
    )


def action(elem, doc):
    """Remove Vimwiki tag lines, e.g., :tag1:tag2:.

    Pandoc filter using panflute

    In-line tags in paragraphs and lists remain.
    """
    if not isinstance(elem, pf.Para):
        return None

    tag_rows = [
        is_tag_row(row)
        for is_break, row in groupby(
            elem.content, key=lambda e: isinstance(e, (pf.SoftBreak, pf.LineBreak))
        )
        if not is_break
    ]
    # return None -> element unchanged
    # return [] -> delete element
    if not tag_rows or not tag_rows[0]:
        return None
    if all(tag_rows):
        return []

    pf.debug(elem.content)
    raise AttributeError(
        "Vimwiki tagline should follow the item tagged. "
        "Try moving the tagline below the paragraph."
    )


def finalize(doc):
    """Post-filter."""


def main(doc=None):
    """Remove Vimwiki tag lines.

    Pandoc filter using panflute
    """
    return pf.run_filter(action, prepare=prepare, finalize=finalize, doc=doc)


if __name__ == "__main__":
    main()
