"""Locate fixtures in the workspace or in the sibling submission Testcase folder."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTCASES = ROOT / 'testcases'
if not (TESTCASES / 'manifest.json').exists():
    TESTCASES = ROOT.parent.parent / 'Testcase' / 'testcases'


def resolve_file(relative):
    parts = Path(relative).parts
    return TESTCASES.joinpath(*parts[1:]) if parts and parts[0] == 'testcases' else ROOT / relative
