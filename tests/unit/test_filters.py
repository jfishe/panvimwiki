"""Unit Tests pandoc filters Vimwiki files."""

import io
import subprocess
from itertools import chain
from pathlib import Path

import pypandoc
import pytest

from panvimwiki.filter.definition_list_pandoc import definition_list_pandoc
from panvimwiki.filter.prefilter import prefilter

FORMAT = "markdown+wikilinks_title_after_pipe-task_lists-citations"


def pandoc_filter_fixture():
    """Parameterize panflute filter script input and expected output.

    Assume filter/ contains filter_name.wiki and filter_name.out.md where
    filter_name.py is an installed console script that converts from .wiki to
    out.md.

    Raises
    ------
    TypeError : 'invalid api version', [1, 20]
                panflute requires pandoc-types >= 1.22

    """
    prefilter_input: Path = Path(__file__).parents[0] / "prefilter"
    filter_input: Path = Path(__file__).parents[0] / "filter"
    postfilter_input: Path = Path(__file__).parents[0] / "postfilter"

    for wiki_input in chain(
        prefilter_input.glob("*.*"),
        filter_input.glob("*.*"),
        postfilter_input.glob("*.*"),
    ):
        filters = str(wiki_input.stem)
        markdown_output: Path = wiki_input.parent / "out" / wiki_input.name
        markdown_output = markdown_output.with_suffix(markdown_output.suffix + ".md")

        if prefilter_input == wiki_input.parent:
            with open(wiki_input) as fin:
                filter_out = subprocess.run(
                    filters,
                    capture_output=True,
                    encoding="utf8",
                    stdin=fin,
                    check=True,
                )

            if wiki_input.suffix == ".wiki":
                test_input = pypandoc.convert_text(
                    str(filter_out.stdout),
                    to="markdown",
                    format="vimwiki",
                )
            else:
                test_input = pypandoc.convert_text(
                    str(filter_out.stdout),
                    to="markdown",
                    format=FORMAT,
                )
            filters = "plain_text_pre_filter/" + filters + str(wiki_input.suffix)
        elif filter_input == wiki_input.parent:
            if wiki_input.suffix == ".wiki":
                test_input = pypandoc.convert_file(
                    str(wiki_input),
                    to="markdown",
                    format="vimwiki",
                    filters=[
                        filters,
                    ],
                )
            else:
                test_input = pypandoc.convert_file(
                    str(wiki_input),
                    to="markdown",
                    format=FORMAT,
                    filters=[
                        filters,
                    ],
                )
            filters = "pandoc_filter/" + filters + str(wiki_input.suffix)
        elif postfilter_input == wiki_input.parent:
            stdin = pypandoc.convert_file(
                source_file=wiki_input,
                format=FORMAT,
                to="markdown",
                extra_args=("--standalone", "--wrap", "none"),
            )
            filter_out = subprocess.run(
                filters,
                capture_output=True,
                encoding="utf8",
                input=stdin,
                check=True,
            )

            test_input = filter_out.stdout
            filters = "plain_text_post_filter/" + filters + str(wiki_input.suffix)
        else:
            continue

        with open(markdown_output) as f:
            expected = f.read()

        yield pytest.param(test_input, expected, id=filters)


@pytest.mark.parametrize(
    "test_input, expected",
    tuple(pandoc_filter_fixture()),
)
def test_pandoc_filter(test_input: str, expected: str):
    """Test pandoc python filters wiki to produce expected markdown.

    Parameters
    ----------
    test_input : Converted Vimwiki to Markdown

    expected : Expected Markdown

    Returns
    -------
    None

    """
    assert test_input == expected


@pytest.mark.parametrize(
    "tagline",
    [
        pytest.param(
            ":TagShouldNotAppear:TagShouldNotAppear2:\n"
            "[[mailto:Hancock, John R. <none@nowhere.org>|Hancock, John R.]]:: "
            "below the tagline. "
            "Pandoc Vimwiki reader parses this as one paragraph, "
            "with a Softbreak between.\n",
            id="above",
        ),
        pytest.param(":a:\ntext\n:b:\n", id="above_and_below"),
    ],
)
def test_delete_tag_lines_disorder(tagline: str):
    """test_delete_tag_lines_disorder.

    Given tagline above tagged paragraph, raise AttributeError with helpful
    error message.
    """
    match = (
        "Vimwiki tagline should follow the item tagged. "
        "Try moving the tagline below the paragraph."
    )
    with pytest.raises(RuntimeError, match=match) as excinfo:
        pypandoc.convert_text(
            tagline,
            to="markdown",
            format="vimwiki",
            filters=["delete_tag_lines"],
            encoding="utf8",
        )
    assert "AttributeError" in str(excinfo.value)


@pytest.mark.parametrize(
    "test_input, expected",
    [
        pytest.param(":computer:\n", "", id="emoji_tag"),
        pytest.param(":work:computer:\n", "", id="tags"),
        pytest.param(":a: :b:\n", "", id="spaced_tags"),
        pytest.param("- item\n:a:b:\n", "- item\n", id="below_list_item"),
        pytest.param("Term:: def\n:a:\n", "Term:: def\n", id="below_definition"),
        pytest.param("para\n:a:\n", "para\n", id="below_paragraph"),
        pytest.param(" :smile:\n", " :smile:\n", id="indented_emoji"),
        pytest.param("- a\n  :b:\n", "- a\n  :b:\n", id="wrapped_inline_tag"),
        pytest.param(":smile: hello\n", ":smile: hello\n", id="leading_emoji"),
        pytest.param("Fix :computer:\n", "Fix :computer:\n", id="inline_tag"),
        pytest.param("```\n:a:\n```\n", "```\n:a:\n```\n", id="fenced_code"),
        pytest.param("::: {.x}\na\n:::\n", "::: {.x}\na\n:::\n", id="fenced_div"),
    ],
)
def test_delete_tag_lines_markdown(test_input: str, expected: str):
    """Given Vimwiki markdown, delete only tag lines from the first column."""
    filter_out = subprocess.run(
        "delete_tag_lines_markdown",
        capture_output=True,
        encoding="utf8",
        input=test_input,
        check=True,
    )
    assert filter_out.stdout == expected


@pytest.mark.parametrize(
    "test_input",
    [":book:work:", ":smile: hello world", "[x]{.foo} hello"],
)
def test_delete_tag_lines_leading_span(test_input: str):
    """Given a paragraph starting with a Span other than a tag, keep it."""
    kwargs = {
        "to": "markdown",
        "format": "commonmark_x+wikilinks_title_after_pipe",
        "encoding": "utf8",
    }
    expected = pypandoc.convert_text(test_input, **kwargs)
    assert expected.strip()
    assert (
        pypandoc.convert_text(test_input, filters=["delete_tag_lines"], **kwargs)
        == expected
    )


@pytest.mark.parametrize(
    "test_input",
    [
        pytest.param(":a: middle text :b:", id="text_between_tags"),
        pytest.param(":a: text", id="leading_tag"),
        pytest.param(":a: `code` :b:", id="code_between_tags"),
        pytest.param(":a: TODO :b:", id="span_between_tags"),
        pytest.param(":a: one\ntwo :b:", id="wrapped_text"),
    ],
)
def test_delete_tag_lines_keeps_text(test_input: str):
    """Given a paragraph with text beside its in-line tags, keep it."""
    kwargs = {"to": "markdown", "format": "vimwiki", "encoding": "utf8"}
    expected = pypandoc.convert_text(test_input, **kwargs)
    assert expected.strip()
    assert (
        pypandoc.convert_text(test_input, filters=["delete_tag_lines"], **kwargs)
        == expected
    )


@pytest.mark.parametrize("test_input", [":a:", ":a:b:", ":a: :b:", ":a:b:\n:c:"])
def test_delete_tag_lines_only_tags(test_input: str):
    """Given a paragraph of only tags, delete it."""
    filter_out = pypandoc.convert_text(
        test_input,
        to="markdown",
        format="vimwiki",
        filters=["delete_tag_lines"],
        encoding="utf8",
    )
    assert filter_out.strip() == ""


def test_delete_bullet_star_wrapped():
    """test_delete_bullet_star_wrapped.

    Given a wrapped star bullet, delete the bullet and its wrapped lines (#1).
    """
    bullet = (
        "* Lorem ipsum dolor sit amet, consectetur adipisicing elit, sed do\n"
        "  tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim\n"
        "  quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea\n"
        "  consequat. Duis aute irure dolor in reprehenderit in voluptate velit\n"
    )
    filter_out = subprocess.run(
        "delete_bullet_star",
        capture_output=True,
        encoding="utf8",
        input=bullet,
        check=True,
    )
    assert filter_out.stdout == ""


def test_definition_list_pandoc_before_fence():
    """Given a code fence after a definition list, separate and keep the code."""
    lines = ["Term:: def", "```", "a:: b", "```"]
    expected = ["Term", ": def", "", "```", "a:: b", "```"]
    assert definition_list_pandoc(lines) == expected


def test_prefilter_keeps_continuation(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    """Given delete_continuation=False, delete only the matching line."""
    # fileinput reads file names from sys.argv and falls back to stdin.
    monkeypatch.setattr("sys.argv", ["prefilter"])
    monkeypatch.setattr("sys.stdin", io.StringIO("keep\n* drop\n  child\n"))
    prefilter(delete=r"^\* ")
    assert capsys.readouterr().out == "keep\n  child\n"
