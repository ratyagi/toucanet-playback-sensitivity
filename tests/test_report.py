"""Tests for the report builder. Run: python tests/test_report.py"""
import re
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
import make_report as mr  # noqa: E402

T = REPO / "results" / "tables"


def build():
    return mr.build_report(pd.read_csv(T / "variant_results.csv"), pd.read_csv(T / "decision_summary.csv"),
                           pd.read_csv(T / "placebo_results.csv"), pd.read_csv(T / "variant_recorder_results.csv"),
                           pd.read_csv(T / "yamnet_split_summary.csv"),
                           tuple(pd.read_csv(T / f"robustness_{n}.csv") for n in ("count_model", "leave_own_day", "leave_one_recorder")),
                           pd.read_csv(T / "listening_summary.csv"),
                           (REPO / "reference" / "dataset_checksum.txt").read_text().split()[0])


def test_table_shape_and_interval():
    t = mr.results_table(pd.read_csv(T / "variant_results.csv"))
    assert len(t) == 14  # 7 variants x 2 hypotheses
    assert ((t["ci_high"] - t["ci_low"]) / 2 / t["standard_error"] - 1.96).abs().max() < 1e-9
    assert (t["n_events"] > 0).all()


def test_report_matches_tables():
    text = build()
    assert "## Pre-registered verdict: Inconclusive" in text and "## Answer: The apparent response is the direct sound of the people" in text
    v1 = mr.results_table(pd.read_csv(T / "variant_results.csv")).query("variant_id == '1' and hypothesis == 'primary_call_rate'").iloc[0]
    assert f"{v1['estimate']:+.2f}" in text and f"{v1['two_sided_p']:.2f}" in text


def test_report_style():
    text = build()
    assert "—" not in text and "–" not in text  # no em or en dashes
    assert "honest" not in text.lower()
    assert len(text.splitlines()) < 110  # about one to two pages


def test_verdict_labels():
    text = build()
    assert "final report for handover" in text and not re.search(r"\bpending\b", text.lower())
    assert "11 complete isolated, 11 complete overlapping, 7 incomplete" in text
    assert "DRAFT" not in text
    assert "post-playback" not in text.lower() and "direct playback" not in text.lower()


def test_listening_and_recommendation_match_tables():
    text = build()
    lt = pd.read_csv(T / "listening_summary.csv").set_index("group")
    neg = lt.loc["yamnet_negative_all"]
    assert f"{int(neg['yes'])} of {int(neg['n'])} did" in text
    assert f"{100 * neg['share_yes_pool_weighted']:.0f}% weighted" in text
    assert "**No-go for using the disturbance signal as an ecological-response label.**" in text
    assert "**Go for using it as a human-presence label.**" in text and "written after the results were known" in text
    assert "not independent" in text
    assert "is not ruled out" in text


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok  {name}")
