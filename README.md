---
reference-links: true
---

# Filter and convert Vimwiki notes using pandoc

[![CI](https://github.com/jfishe/panvimwiki/actions/workflows/ci.yml/badge.svg)](https://github.com/jfishe/panvimwiki/actions)
[![PyPI](https://img.shields.io/pypi/v/panvimwiki.svg)](https://pypi.org/project/panvimwiki)
[![Release](https://img.shields.io/github/v/release/jfishe/panvimwiki)](https://github.com/jfishe/panvimwiki/releases)
[![License](https://img.shields.io/github/license/jfishe/panvimwiki)](LICENSE.txt)
[![Coverage Status](https://coveralls.io/repos/github/jfishe/panvimwiki/badge.svg?branch=main)](https://coveralls.io/github/jfishe/panvimwiki?branch=main)
[![Python](https://img.shields.io/pypi/pyversions/panvimwiki.svg)](https://pypi.org/project/panvimwiki)
[![Docs](https://readthedocs.org/projects/panvimwiki/badge/?version=latest)](https://panvimwiki.readthedocs.io)
[![Issues](https://img.shields.io/github/issues/jfishe/panvimwiki)](https://github.com/jfishe/panvimwiki/issues)

## Introduction

Panvimwiki provides tools for conversion to Microsoft Word docx
or other output formats supported by [Pandoc]. Panvimwiki provides command line
tools as well as Vim commands to concatenate and convert Diary Notes or convert
any Vimwiki note.

## Installation

Panvimwiki has three parts, and each one is installed separately:

1. [Pandoc].
2. The command line filters.
   They must be on `PATH`, because the Vim commands also run them.
3. The Vim plugin, plus the panvimwiki Python package
   where Vim's [:python3] can import it.

### Pandoc

Panvimwiki requires [Pandoc].
Installation with [pixi] is recommended because the system version, e.g.,
with Ubuntu, may be too old.
Or download from the website.
[Pypandoc] supports binary installation of pandoc.

### Command Line Filters

Install the filters as an isolated tool with [uv] (or `pipx`):

```bash
uv tool install panvimwiki
uv tool update-shell # Add ~/.local/bin to PATH, if needed.
which delete_bullet_star # Windows: where delete_bullet_star
```

### Vim Plugin

Using the Vim 8 native packages,
panvimwiki should install in `pack/*/opt/panvimwiki`
because it depends on [:python3].

```bash
# Adjust dest to suit, e.g., $HOME/vimfiles/pack/vimwiki/opt/panvimwiki
dest="$HOME/.vim/pack/vimwiki/opt/panvimwiki"
git clone https://github.com/jfishe/panvimwiki.git "$dest"
```

Panvimwiki requires Vim compiled with Python 3,
so add the following to [vimrc] prior to [:filetype-plugin-on].
See [:packadd] for an explanation.
Otherwise, install panvimwiki in `pack/*/start/panvimwiki`.

```vim
if has('python3')
  packadd! panvimwiki
endif
```

### Python Package for Vim

The commands run `:python3 import panvimwiki` inside Vim,
so the package must be installed for Vim's Python,
which may differ from the Python on `PATH`.
First, ask Vim which Python it uses:

```vim
:py3 import sys; print(sys.version)
:echo has('python3_dynamic')
```

Then create a virtual environment with the same Python minor version
(panvimwiki requires Python 3.10 or later).
For example, with a [uv] project next to your vimrc:

```bash
cd ~/.vim # Windows: ~/vimfiles
uv init --bare
uv python pin 3.13 # Use the version Vim reported.
# Linux system Vim only (see Platform notes); --clear replaces any .venv.
uv venv --system-site-packages --python-preference=system --clear
uv add panvimwiki
```

Tell panvimwiki where the environment's `site-packages` is with
[g:panvimwiki_python_path], before `packadd! panvimwiki`:

```vim
" Linux and macOS:
let g:panvimwiki_python_path = '~/.vim/.venv/lib/python3.*/site-packages'
" Windows:
let g:panvimwiki_python_path = '~/vimfiles/.venv/Lib/site-packages'
```

Prefer this to setting `$PYTHONPATH`.
Child processes inherit `$PYTHONPATH`,
so it also changes the Python used by the filters and by pandoc.

```vim
" $VIMRUNTIME/**/autoload/dist/vim9.vim :79-93:
" g:Openprg defaults to 'explorer.exe' on Windows and WSL if it's in PATH,
" 'xdg-open' on Linux, and 'open' on MacOS.
if has('unix') && !has('macunix') && executable('xdg-open')
  " Linux or other Unix-like system (excluding macOS)
  let g:Openprg = 'xdg-open'
endif
```

Vim 9 assumes Windows paths if `explorer.exe` is executable from WSL.
[VimwikiConvert!](#vimwikiconvert) will not open Word correctly.

Platform notes:

- Linux system Vim is linked to the distribution's Python,
  and other Vim plugins may rely on packages installed with apt
  (or another system package manager).
  Build the environment on
  that same interpreter with `--python-preference=system`,
  so uv does not substitute its own Python build.
  Use `--system-site-packages`
  so the apt packages stay visible instead of being replaced by different
  copies.
  To keep later `uv sync` runs on the system interpreter,
  also add `python-preference = "system"` under `[tool.uv]` in `pyproject.toml`.
  [g:panvimwiki_python_path] adds the environment after the system directories,
  so when apt also provides one of panvimwiki's dependencies (e.g.,
  `python3-dateutil`), Vim imports the apt copy.
  If that copy is older than panvimwiki requires, upgrade it with apt,
  or remove it if no other package needs it.
- Windows Vim loads Python dynamically.
  Set [pythonthreedll] (and [pythonthreehome] if needed) to the base interpreter
  of the environment.
  That interpreter is the `home =` entry in `.venv/pyvenv.cfg`.
- Neovim runs Python in a separate host process,
  so the version does not need to match.
  Add `pynvim` to the environment
  (`uv add pynvim`)
  and point [g:python3_host_prog] at it, e.g.,
  `let g:python3_host_prog = expand('~/.vim/.venv/bin/python')`.
  `g:panvimwiki_python_path` is not needed.

Check the installation from Vim:

```vim
:py3 import panvimwiki; print(panvimwiki.__file__)
```

Install [Conquer of Completion (CoC)] to use [completion](#completion).

## Usage

### Completion

Conquer of Completion (CoC) can complete [Vim-Zettel] YAML header fields:

- `type:` note, literature, reference, or index.
- `status:` Create, Process, or Reviewed.

Refer to `:h vim-zettel.txt`, especially `:h g:zettel_options`.

### Command Line Shell

Panvimwiki provides plain text pre-filters and pandoc filters
for use from the command line.

For example from a bash prompt:

```bash
cat $HOME/vimwiki/diary/* |
  delete_bullet_star |
  delete_task_pending |
  pandoc --from=vimwiki --to=markdown \
    --filter=delete_tag_lines \
    --filter=delete_taskwiki_heading \
    --filter=delete_empty_heading
```

From python:

```python
from pathlib import Path
from panvimwiki.convert import convert

PREFILTER = (
    "delete_bullet_star",
    "delete_task_pending",
)
FILTER = (
    "delete_tag_lines",
    "delete_empty_heading",
    "delete_taskwiki_heading",
)
EXTRA_ARGS = (
    "--shift-heading-level-by",
    "1",
    "--data-dir",
    str(Path.home() / "vimwiki_html/templates"),
)

convert(
    inputfile=str(Path.home() / "vimwiki/index.wiki"),
    outputfile=str(Path.home() / "vimwiki_html/markdown/index.md"),
    to="markdown",
    prefilters=PREFILTER,
    filters=FILTER,
    extra_args=EXTRA_ARGS,
)
```

#### Pre-Filters

##### delete_bullet_star

Remove unordered lists which use the star (asterisk) bullet marker.

The pre-filter does not remove task list items (see [delete_task_pending]).
The pre-filter also deletes the wrapped lines
and nested items of a deleted bullet, i.e.,
the following lines indented more than the bullet, up to a blank line.

```bash
echo '- Bulleted list item 1 should appear' \
  '* Bulleted list item 6 should NOT appear' |
  delete_bullet_star
```

```text
- Bulleted list item 1 should appear
```

##### delete_task_pending

Delete pending tasks, including their wrapped lines and nested items.

```bash
echo '- [ ] Bulleted list done0 item 0 should NOT appear' \
  '- [.] Bulleted list done1 item 1 should appear' |
  delete_task_pending
```

```text
- [.] Bulleted list done1 item 1 should appear
```

##### delete_tag_lines_markdown

Delete lines which only contain Vimwiki tags from Vimwiki markdown.
Tag lines begin in the first column.
Indent a line which only contains emoji to keep it.
For Vimwiki syntax use the pandoc filter, [delete_tag_lines].

```bash
printf '# Heading\n:work:computer:\n\n :smile:\n' |
  delete_tag_lines_markdown
```

```text
# Heading

 :smile:
```

#### Pandoc Filters

Panvimwiki provides plain text pre-filters,
pandoc filters and post-filters for use from the command line.

##### delete_tag_lines

Delete lines which only contain Vimwiki tags, e.g., ':tag1:tag2:'.
Requires `pandoc --from=vimwiki`.
For Vimwiki markdown use the pre-filter, [delete_tag_lines_markdown].

##### delete_empty_heading

Remove headings that do not have any children or paragraphs.
Remove tag lines first, [delete_tag_lines]
or the heading is not considered empty.

##### delete_taskwiki_heading

#### Post-Filters

##### reference_citation

Convert citations to a reference list.

`Example.md`:

```markdown
::::: {#refs .references .csl-bib-body .hanging-indent entry-spacing="0"}
::: {#ref-bloggs-jones .csl-entry}
Bloggs, A. J., and X. Y. Jones. 1959. "Title Title Title Title Title Title
Title Title Title Title." _Journal Journal Journal_. :::

::: {#ref-chomsky-73 .csl-entry}
Chomsky, N. 1973. "Conditions on Transformations." In _A Festschrift for Morris
Halle_, edited by S. R. Anderson and P. Kiparsky. New York: Holt, Rinehart &
Winston.
:::
:::::
```

`reference_citation < Example.md` produces:

```markdown
[#ref-bloggs-jones]: Bloggs, A. J., and X. Y. Jones. 1959. "Title Title Title Title
Title Title Title Title Title Title." _Journal Journal Journal_.

[#ref-chomsky-73]: Chomsky, N. 1973. "Conditions on Transformations." In _A
Festschrift for Morris Halle_, edited by S. R. Anderson and P. Kiparsky.
New York: Holt, Rinehart & Winston.
```

###### wikilink_markdown

Convert [Pandoc] markdown tasks and wikilinks to `:h vimwiki-todo-lists`
and markdown links compatible with `:h vimwiki-syntax-links`.
Restore Vimwiki done tasks, `- [X]`, from [Pandoc] `- [x]`.
Rejoin task lists that [Pandoc] splits with an empty HTML comment, `<!-- -->`,
e.g., a `- [X]` task followed by a `- [.]` task.

### Commands

#### Local Commands

These commands are only available
(and meaningful) when you are currently in a Vimwiki file.

##### VimwikiConvert[!]

Convert the current Vimwiki buffer.
With !, open with default viewer.

Convert the current Vimwiki [:buffer] to the selected output format
(default: docx) specified in [g:panvimwiki_settings].

Copy the path to the Word file to the clipboard register "+ [quoteplus].
On Windows Subsystem for Linux (WSL),
convert the path from POSIX to Windows before copying to clipboard.

Remove extraneous info:

- Vimwiki tag lines, e.g., :tag1:tag2:
- Not started tasks, e.g., - [ ] Task1
- Non-task bullet lines, e.g., `* [[URI|Description]]` or `* Text`
- Remove empty parent/child headings.

If in markdown format, convert Vimwiki definition lists to [definition_lists].

##### VimwikiConvertWeek[!]

Concatenate DiaryNotes for Monday through current buffer and convert.
With !, open in default viewer.

After concatenating DiaryNotes for the week, behave as [VimwikiConvert].

##### VimwikiReference

If in markdown format, expand [Pandoc Citations] in the current file
and append to the end of the file.
The Yaml metadata should [specify the bibliographic data]
and the [Citation Style Language (CSL)].

Add the following to `.markdownlint.yml` to suppress `MD033`:

```yaml
# MD033/no-inline-html : Inline HTML :
# https://github.com/DavidAnson/markdownlint/blob/main/doc/md033.md
MD033:
  # MD033/no-inline-html Inline HTML [Element: div]
  # Allowed elements
  allowed_elements:
    - "div"
```

`VimwikiReference` overwrites the file, so Vim may prompt to reload the buffer
(cf. Warning `:h W12`).
If you choose not to reload the buffer,
`:h :DiffOrig` facilitate review of the changes.

##### VimwikiMarkdownFormat

If in markdown format, convert `:h vimwiki-syntax-links`
[wikilinks_title_after_pipe] to [Inline links], without the "wikilink" title
that pandoc adds by default.
Preserve `:h vimwiki-todo-lists`, using [task_lists].
Preserve `:h vimwiki-syntax-lists` definition lists, using [definition_lists].

`VimwikiMarkdownFormat` overwrites the file,
so Vim may prompt to reload the buffer (cf. Warning `:h W12`).
If you choose not to reload the buffer,
`:h :DiffOrig` facilitate review of the changes.

### Settings

#### Global Settings

##### g:panvimwiki_settings

Optionally add the following to or, preferably, '~/.vim/plugin/vimwiki.vim'.
Panvimwiki defaults to docx format, without extra_args.

```vim
let g:panvimwiki_settings = {
      \ 'extra_args': [ '--shift-heading-level-by', '1',
      \ '--data-dir', '~/vimwiki_html/templates/'
      \ ],
      \ 'format': 'docx'
      \ }
```

##### g:panvimwiki_python_path

A String or List of directories to add to Vim's Python `sys.path` with
`site.addsitedir()`.
Use it for a virtual environment's `site-packages`
(see [Python Package for Vim](#python-package-for-vim)).
Each entry is expanded with `glob()`, so `~` and wildcards work.
Set it before panvimwiki loads, i.e., before `packadd! panvimwiki`.

```vim
let g:panvimwiki_python_path = [
      \ '~/.vim/.venv/lib/python3.*/site-packages',
      \ ]
```

## Development and Testing

Pandoc is required for testing; install it separately
(see [Installation](#installation)).
Then create an isolated Python environment with [uv]:

```bash
git clone https://github.com/jfishe/panvimwiki.git
cd panvimwiki
uv sync --all-extras --dev --group=testing
```

```bash
tox -av        # List tox commands and descriptions.
tox --recreate # Build the package and run tests with python and Vader.
tox -e vim     # Run Vader tests and generate coverage report.
# Run Vader tests and view results with Vim.
vim -Nu tests/vim/vimrc -c 'Vader tests/vim/*.vader'
```

<!-- References -->

<!-- markdownlint-disable MD051 -->

[:buffer]: https://neovim.io/doc/user/windows.html#%3Abuffer
[:filetype-plugin-on]: https://neovim.io/doc/user/filetype/#filetypes
[:packadd]: https://neovim.io/doc/user/repeat.html#%3Apackadd
[:python3]: https://neovim.io/doc/user/if_pyth/#python3
[citation style language (csl)]: https://pandoc.org/MANUAL.html#specifying-a-citation-style
[conquer of completion (coc)]: https://github.com/neoclide/coc.nvim
[definition_lists]: https://pandoc.org/MANUAL.html#extension-definition_lists
[delete_tag_lines]: #delete_tag_lines
[delete_tag_lines_markdown]: #delete_tag_lines_markdown
[delete_task_pending]: #delete_task_pending
[g:panvimwiki_python_path]: #g-panvimwiki-python-path
[g:panvimwiki_settings]: #g-panvimwiki-settings
[g:python3_host_prog]: https://neovim.io/doc/user/provider/#g%3Apython3_host_prog
[inline links]: https://pandoc.org/MANUAL.html#inline-links
[pandoc]: https://pandoc.org/
[pandoc citations]: https://pandoc.org/MANUAL.html#citation-syntax
[pixi]: https://pixi.prefix.dev/
[pypandoc]: https://github.com/JessicaTegner/pypandoc?tab=readme-ov-file#installing-via-pip
[pythonthreedll]: https://vimhelp.org/options.txt.html#%27pythonthreedll%27
[pythonthreehome]: https://vimhelp.org/options.txt.html#%27pythonthreehome%27
[quoteplus]: https://neovim.io/doc/user/provider/#quoteplus
[specify the bibliographic data]: https://pandoc.org/MANUAL.html#specifying-bibliographic-data
[task_lists]: https://pandoc.org/MANUAL.html#extension-task_lists
[uv]: https://github.com/astral-sh/uv
[vim-zettel]: https://github.com/michal-h21/vim-zettel
[vimrc]: https://neovim.io/doc/user/starting.html
[vimwikiconvert]: #vimwikiconvert
[wikilinks_title_after_pipe]: https://pandoc.org/MANUAL.html#extension-wikilinks_title_after_pipe
