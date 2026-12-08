"""Tests for the final deck builder. Run: python tests/test_deck.py"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
import make_deck as md  # noqa: E402

T = REPO / "results" / "tables"


def test_deck_matches_tables_and_style():
    text = md.build()
    lt = pd.read_csv(T / "listening_summary.csv").set_index("group")
    neg = lt.loc["yamnet_negative_all"]
    assert f"{int(neg['yes'])} of {int(neg['n'])} unflagged clips" in text
    gate = pd.read_csv(T / "decision_summary.csv").query("variant == 'v1_original'").iloc[0]
    assert f"{gate['two_sided_p']:.2f}" in text
    assert text.count('<section class="slide') == 7
    assert "—" not in text and "–" not in text and "honest" not in text.lower()
    assert "DRAFT" not in text and "post-playback" not in text.lower()
    assert "the response is the people, not the animals" in text.lower() and "<b>No-go</b> as an ecological-response label" in text
    assert "--bg:#faf6ee" in text and "--bg:#ffffff" not in text  # off-white page background, never white


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok  {name}")
