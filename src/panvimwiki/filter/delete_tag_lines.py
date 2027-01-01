#!/usr/bin/env python3
"""Remove Vimwiki tag lines, e.g., :tag1:tag2:.

Pandoc filter using panflute
"""

import panflute as pf


def prepare(doc):
    """Pre-filter."""
    doc.tagline = False


def starts_with_tag(elem) -> bool:
    """Return whether elem starts with a Vimwiki tag.

    Pandoc's vimwiki reader parses a tag as an empty anchor Span followed by a
    Span of class "tag". Other Spans include emoji and bracketed_spans.
    """
    return (
        len(elem.content) > 1
        and isinstance(elem.content[0], pf.Span)
        and isinstance(elem.content[1], pf.Span)
        and "tag" in elem.content[1].classes
    )


def action(elem, doc):
    """Remove Vimwiki tag lines, e.g., :tag1:tag2:.

    Pandoc filter using panflute

    In-line tags in paragraphs and lists remain.
    """
    try:
        if (
            isinstance(elem, pf.Para)
            and starts_with_tag(elem)
            # pyrefly: ignore[missing-attribute]
            and elem.content[-1].classes == ["tag"]  # pyright: ignore [ reportAttributeAccessIssue ]
        ):
            return []
    except AttributeError as err:
        pf.debug(elem.content)
        raise AttributeError(
            "Vimwiki tagline should follow the item tagged. "
            "Try moving the tagline below the paragraph."
        ) from err
    # return None -> element unchanged
    # return [] -> delete element
    return None


def finalize(doc):
    """Post-filter."""


def main(doc=None):
    """Remove Vimwiki tag lines.

    Pandoc filter using panflute
    """
    return pf.run_filter(action, prepare=prepare, finalize=finalize, doc=doc)


if __name__ == "__main__":
    main()
