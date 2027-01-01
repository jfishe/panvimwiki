#!/usr/bin/env python3
"""Trim nanosecond times in a Vim profile to microseconds for covimerage.

Recent Vim, e.g., 9.1.1230, writes profile times with nine decimals. covimerage
expects six and slices each line at a fixed column, so it reports executed
function bodies as missed. Profiles with six decimals pass through unchanged.

Example
-------
.. code:: bash

    python tools/normalize_profile.py tmp/vim-profile.txt tmp/vim-profile-us.txt

"""

from __future__ import annotations

import re
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path

TIME = r"[ \d]{3}\.\d{9}"
"""Seconds with nine decimals."""
TIMED = re.compile(
    rf"^(?P<count> *\d+ )(?P<total>{TIME}| {{13}}) (?P<self>{TIME}| {{13}}) "
)
"""Count, total and self time columns. Vim leaves one time blank if equal."""
UNTIMED = " " * 34
"""Blank columns of a function line which Vim did not execute."""


def normalize_profile(lines: Iterable[str]) -> Iterator[str]:
    """Trim nine decimal times to six.

    Parameters
    ----------
    lines
        Vim profile lines without line endings.

    Yields
    ------
    str
        Line with the column widths that covimerage expects.

    """
    lines = list(lines)
    if not any(re.match(rf"^ *\d+ .*?{TIME} ", line) for line in lines):
        yield from lines
        return

    in_function = False
    for line in lines:
        if line.startswith(("SCRIPT  ", "FUNCTION  ")):
            in_function = line.startswith("FUNCTION  ")
        elif (match := TIMED.match(line)) is not None:
            line = (
                f"{match['count']}{match['total'][:-3]} {match['self'][:-3]} "
                f"{line[match.end() :]}"
            )
        elif in_function and line.startswith(UNTIMED):
            # Vim only widens the blank columns of functions, not of scripts.
            line = line[6:]
        yield line


def main() -> None:
    """Normalize the profile in argv[1] and write it to argv[2]."""
    source, target = map(Path, sys.argv[1:])
    lines = source.read_text(encoding="utf-8", errors="replace").split("\n")
    target.write_text("\n".join(normalize_profile(lines)), encoding="utf-8")


if __name__ == "__main__":
    main()
