"""Test tools/normalize_profile.py, which tox -e vim runs before covimerage."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[2] / "tools/normalize_profile.py"

MICROSECONDS = [
    "SCRIPT  /a.vim",
    "count     total (s)      self (s)",
    "    1              0.000003 let a = 1",
    " " * 28 + "  return 1",
    "",
    "FUNCTION  A()",
    "count     total (s)      self (s)",
    "    2   0.000007   0.000004   call B()",
    " " * 28 + "  return 1",
]
NANOSECONDS = [
    "SCRIPT  /a.vim",
    "count     total (s)      self (s)",
    "    1                 0.000003169 let a = 1",
    " " * 28 + "  return 1",
    "",
    "FUNCTION  A()",
    "count     total (s)      self (s)",
    "    2   0.000007243   0.000004178   call B()",
    " " * 34 + "  return 1",
]


@pytest.mark.parametrize(
    "profile",
    [
        pytest.param(NANOSECONDS, id="trim_nine_decimals"),
        pytest.param(MICROSECONDS, id="keep_six_decimals"),
    ],
)
def test_normalize_profile(tmp_path: Path, profile: list[str]):
    """Given a Vim profile, write the column widths covimerage expects."""
    source = tmp_path / "profile.txt"
    target = tmp_path / "normalized.txt"
    source.write_text("\n".join(profile), encoding="utf-8")
    subprocess.run([sys.executable, str(SCRIPT), str(source), str(target)], check=True)
    assert target.read_text(encoding="utf-8").split("\n") == MICROSECONDS
