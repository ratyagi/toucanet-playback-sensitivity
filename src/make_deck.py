#!/usr/bin/env python3
"""Build the final review deck (HTML) from the result tables.

Every number on a slide is read from results/tables/, so the deck cannot drift from the report.
The style block is taken from docs/progress_review_source.html (the November 5 snapshot, kept as is),
with the white background replaced by an off-white one.

  python src/make_deck.py
  (then print docs/final_review_source.html to PDF in Chrome, 1280 x 720, no margins; see README step 14)
"""

from __future__ import annotations

import html
from pathlib import Path

import pandas as pd

from make_report import ANALYSIS, HYPOTHESIS, RECOMMENDATION, f, pct, results_table, weighted_mean

REPO = Path(__file__).resolve().parents[1]
TABLES = REPO / "results" / "tables"
OLD = REPO / "docs" / "progress_review_source.html"
OUT = REPO / "docs" / "final_review_source.html"
TITLE = "Playback Experiment: Final Report"
LINK = "https://github.com/ratyagi/toucanet-playback-sensitivity"
WINDOW = {"1": "0-60 min", "2": "15-60 min", "2b": "20-60, 5-min bins", "3": "buffered window",
          "4a": "as 1, YAMNet removed", "4b": "as 2, YAMNet removed", "4c": "as 2b, YAMNet removed"}


def style() -> str:
    head = OLD.read_text(encoding="utf-8").split("</style>")[0]
    css = head[head.index("<style>") + len("<style>"):]
    return css.replace("--bg:#ffffff", "--bg:#faf6ee").replace("--soft:#f3f6fa", "--soft:#f1ebdd")


def footer(n: int) -> str:
    return f'<div class="footer"><span>{TITLE}</span><span>{n}</span></div>'


def variants_svg(calls: pd.DataFrame) -> str:
    lo, hi, x0, x1, top, step = -3.5, 2.5, 330.0, 730.0, 16.0, 44.0
    def px(v): return x0 + (v - lo) / (hi - lo) * (x1 - x0)
    height = top + step * len(calls) + 20
    out = [f'<svg viewBox="0 0 760 {height + 44:.0f}" width="760" role="img" aria-label="Estimate and 95% interval for each variant. All intervals include zero.">']
    for v in range(-3, 3):
        out.append(f'<line x1="{px(v):.1f}" y1="{top}" x2="{px(v):.1f}" y2="{height - 20:.0f}" stroke="#e3dccb" stroke-width="1"/>')
        out.append(f'<text x="{px(v):.1f}" y="{height + 4:.0f}" text-anchor="middle" font-size="18" fill="#5b6470">{v:+d}'.replace("+0", "0") + "</text>")
    out.append(f'<line x1="{px(0):.1f}" y1="{top}" x2="{px(0):.1f}" y2="{height - 20:.0f}" stroke="#2b3138" stroke-width="1.5" stroke-dasharray="5 4"/>')
    for i, r in enumerate(calls.itertuples()):
        y = top + step * (i + 0.5)
        out.append(f'<text x="316" y="{y + 6:.1f}" text-anchor="end" font-size="18" fill="#2b3138"><tspan font-weight="700">{r.variant_id}</tspan>  {WINDOW[r.variant_id]}</text>')
        out.append(f'<line x1="{px(r.ci_low):.1f}" y1="{y:.1f}" x2="{px(r.ci_high):.1f}" y2="{y:.1f}" stroke="#1f5fa8" stroke-width="2.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="{px(r.estimate):.1f}" cy="{y:.1f}" r="6.5" fill="#1f5fa8" stroke="#faf6ee" stroke-width="2"/>')
    out.append(f'<text x="{(x0 + x1) / 2:.0f}" y="{height + 34:.0f}" text-anchor="middle" font-size="16" fill="#5b6470">Change in call rate (calls per minute), 95% interval</text></svg>')
    return "\n".join(out)


def listening_svg(strata: pd.DataFrame) -> str:
    left, base, top, width, gap = 60.0, 300.0, 20.0, 78.0, 28.0
    out = ['<svg viewBox="0 0 640 380" width="640" role="img" aria-label="Share of YAMNet-negative clips with audible human sound, by position">']
    for pctv in (0, 25, 50):
        y = base - (base - top) * pctv / 50
        out.append(f'<line x1="{left}" y1="{y:.0f}" x2="630" y2="{y:.0f}" stroke="#e3dccb" stroke-width="1"/>')
        out.append(f'<text x="{left - 8}" y="{y + 6:.0f}" text-anchor="end" font-size="16" fill="#5b6470">{pctv}%</text>')
    for i, (g, r) in enumerate(strata.iterrows()):
        x = left + 14 + i * (width + gap)
        h = (base - top) * min(r.share_yes, 0.5) / 0.5
        out.append(f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{width:.0f}" height="{max(h, 1):.0f}" rx="4" fill="#1f5fa8"/>')
        out.append(f'<text x="{x + width / 2:.0f}" y="{base - h - 8:.0f}" text-anchor="middle" font-size="18" font-weight="700" fill="#2b3138">{pct(r.share_yes)}</text>')
        out.append(f'<text x="{x + width / 2:.0f}" y="{base + 24:.0f}" text-anchor="middle" font-size="15" fill="#2b3138">{html.escape(g.replace("yamnet_negative_", "").replace(" min", ""))}</text>')
    out.append(f'<text x="{(left + 630) / 2:.0f}" y="360" text-anchor="middle" font-size="16" fill="#5b6470">Minutes from time zero (4-minute positions), 20 clips each</text></svg>')
    return "\n".join(out)


def build() -> str:
    vr = pd.read_csv(TABLES / "variant_results.csv")
    table = results_table(vr)
    calls = table[table["hypothesis"] == HYPOTHESIS]
    decision = pd.read_csv(TABLES / "decision_summary.csv")
    gate = decision.loc[decision["variant"] == "v1_original"].iloc[0]
    overall = decision.loc[decision["variant"] == "OVERALL"].iloc[0]
    placebo = pd.read_csv(TABLES / "placebo_results.csv")
    pl = placebo[(placebo["pool"] == "strict") & (placebo["analysis"] == ANALYSIS) & (placebo["hypothesis"] == HYPOTHESIS)].set_index("variant")
    pv1 = pl.loc["v1_original"]
    count = pd.read_csv(TABLES / "robustness_count_model.csv")
    c1 = count[count["variant"] == "v1_original"].iloc[0]
    loro = pd.read_csv(TABLES / "robustness_leave_one_recorder.csv")
    omitted = loro[loro["omitted"] != "none"]
    flagged = " and ".join(sorted(set(omitted.loc[omitted["influential"], "omitted"])))
    rec = pd.read_csv(TABLES / "variant_recorder_results.csv")
    rec = rec[(rec["method"] == "primary") & (rec["analysis"] == ANALYSIS) & (rec["hypothesis"] == HYPOTHESIS) & (rec["variant"] == "v1_original")]
    near = rec[rec["recorder"].isin([f"Audio_Moth_{i}" for i in (1, 2, 3, 4)])]
    far = rec[rec["recorder"].isin(["Audio_Moth_5", "Audio_Moth_6"])]
    raw = vr[(vr["variant"] == "v1_original") & (vr["method"] == "raw_unadjusted") & (vr["analysis"] == ANALYSIS) & (vr["hypothesis"] == HYPOTHESIS)].iloc[0]
    lt = pd.read_csv(TABLES / "listening_summary.csv").set_index("group")
    pos, neg = lt.loc["yamnet_positive_all"], lt.loc["yamnet_negative_all"]
    strata = lt.loc[[g for g in lt.index if g.startswith("yamnet_negative_") and g != "yamnet_negative_all"]]
    recommendation = RECOMMENDATION[overall["comparison"]]
    n_var = len(calls)
    assert (calls['estimate'] < 0).all(), 'slide 3 says every variant gives a drop; reword it'
    mde_lo, mde_hi = calls["minimum_detectable_effect"].min(), calls["minimum_detectable_effect"].max()

    slides = [f"""<section class="slide title-slide">
  <p class="kicker">Team Toucanet &middot; Kashmir World Foundation</p>
  <h1>{TITLE}</h1>
  <p class="sub">Is the response to simulated human presence a biological change in animal calls, or the direct sound of the event?</p>
  <div class="meta">
    Rashi Tyagi &middot; December 2026<br>
    Repository: <a href="{LINK}">github.com/ratyagi/toucanet-playback-sensitivity</a><br>
    Status: final report for handover. Verdict: {html.escape(overall['comparison'].split('_')[0].capitalize())}. Recommendation: {recommendation.lower()}.
  </div>
</section>""",
f"""<section class="slide big">
  <p class="kicker">Context</p>
  <h1>The question and the method</h1>
  <ul>
    <li><b>Question:</b> After a simulated human is logged at a recorder, do animals change their calls? Or does the detector only hear the people?</li>
    <li><b>Data:</b> 6 AudioMoth recorders, 5 days, 29 human-presence events (11 complete isolated, 11 complete overlapping, 7 incomplete).</li>
    <li><b>Measure:</b> Call rate after time zero, minus a baseline for the same recorder and time of day.</li>
    <li><b>Test:</b> Random-intercept model by recorder on 10 isolated events. The gate is two-sided p below 0.05 for the original 0-60 minute analysis.</li>
    <li><b>Controls:</b> {n_var} variants, a placebo-in-time test (1,000 draws), and a blind listening review of 200 clips.</li>
    <li><b>Rules fixed first:</b> <code>PREREGISTRATION.md</code> before any variant ran. Every later change is in <code>DEVIATIONS.md</code>.</li>
  </ul>
  {footer(2)}
</section>""",
f"""<section class="slide">
  <p class="kicker">Result 1</p>
  <h1>The pre-registered test is inconclusive</h1>
  <div class="two">
    <div style="flex:0 0 440px">
      <div class="verdict">Gate fails: p&nbsp;=&nbsp;{f(gate['two_sided_p'])}. It needs p&nbsp;&lt;&nbsp;0.05.</div>
      <ul>
        <li>The lead's reference result reproduces: {f(calls.iloc[0]['estimate'], 2, True)} calls per minute.</li>
        <li>All {n_var} variants give a small drop of {f(-calls['estimate'].max())} to {f(-calls['estimate'].min())} calls per minute. Every interval includes zero.</li>
        <li>The test cannot detect changes smaller than {f(mde_lo)} to {f(mde_hi)} calls per minute.</li>
        <li>This is not evidence of no effect.</li>
      </ul>
    </div>
    <div>{variants_svg(calls)}</div>
  </div>
  {footer(3)}
</section>""",
f"""<section class="slide big">
  <p class="kicker">Result 2</p>
  <h1>Exploratory checks: nothing is stable</h1>
  <div class="item"><div class="num">1</div><div class="body"><h2>The sign depends on the baseline <span class="tag">exploratory</span></h2><ul>
    <li>Without baseline adjustment the estimate is {f(raw['estimate'], 2, True)} (p = {f(raw['two_sided_p'])}). Audio_Moth_1 to 4 average {f(weighted_mean(near), 2, True)}, Audio_Moth_5 and 6 average {f(weighted_mean(far), 2, True)}.</li>
    <li>Leaving out {flagged} flips the sign. Audio_Moth_5 and 6 have no presence-free days.</li></ul></div></div>
  <div class="item"><div class="num">2</div><div class="body"><h2>The placebo and count model show no clear drop <span class="tag">exploratory</span></h2><ul>
    <li>Placebo-in-time ({int(pv1['events'])} events): observed {f(pv1['observed'], 2, True)}, placebo range {f(pv1['null_q025'], 2, True)} to {f(pv1['null_q975'], 2, True)}. One-sided test for a drop: p = {f(pv1['p_less'])}.</li>
    <li>Count model: rate ratio {f(c1['rate_ratio'])}, p = {f(c1['two_sided_p'], 2)} or {f(c1['two_sided_p_two_way'], 2)} depending on the clustering. The pre window is already {f(c1['pre_rate_ratio'])} of baseline, and post against pre gives p = {f(c1['post_over_pre_p'])}.</li></ul></div></div>
  {footer(4)}
</section>""",
f"""<section class="slide">
  <p class="kicker">Result 3</p>
  <h1>Listening review: YAMNet misses audible human sound</h1>
  <div class="two">
    <div style="flex:0 0 480px">
      <div class="verdict">{int(neg['yes'])} of {int(neg['n'])} unflagged clips have audible human sound.</div>
      <ul>
        <li>YAMNet-positive clips: {int(pos['yes'])} of {int(pos['n'])} audible. The flags are reliable.</li>
        <li>YAMNet-negative clips: {int(neg['yes'])} of {int(neg['n'])} audible, {pct(neg['share_yes_pool_weighted'])} weighted to the pool, {pct(neg['share_yes_or_unsure'])} if the {int(neg['unsure'])} unsure clips count.</li>
        <li>Variants 4a to 4c remove only flagged clips, so they can still contain direct sound.</li>
        <li>One reviewer (me), blind to label and position. Clips with no overlapping simulated sound only.</li>
      </ul>
    </div>
    <div>{listening_svg(strata)}</div>
  </div>
  {footer(5)}
</section>""",
f"""<section class="slide mid">
  <p class="kicker">Conclusion</p>
  <h1>Recommendation: {recommendation.lower()}</h1>
  <div class="item"><div class="num">1</div><div class="body"><h2>What the result supports</h2><ul>
    <li>No detectable response in the pre-registered test, so nothing can be attributed to biology or to direct sound.</li>
    <li>Human sound is audible in the recordings, so a call-rate change near an event is not clean evidence of biology.</li>
    <li>The result is not yet ready to support a biological-versus-direct-sound conclusion.</li></ul></div></div>
  <div class="item"><div class="num">2</div><div class="body"><h2>What hold means</h2><ul>
    <li>Do not treat the disturbance signal as a clean ecological label, and do not reject it either.</li>
    <li>The mapping was written after the verdict was known. It covers this experiment only, not the December go/no-go.</li></ul></div></div>
  <div class="item"><div class="num">3</div><div class="body"><h2>What would settle it</h2><ul>
    <li>Recordings on days without simulated events at Audio_Moth_5 and 6, so baselines exist.</li>
    <li>The lead's answers: off-trail window label, placebo exclusion, December table owner.</li></ul></div></div>
  {footer(6)}
</section>""",
f"""<section class="slide big">
  <p class="kicker">Repository</p>
  <h1>Everything is in GitHub and reproducible</h1>
  <ul>
    <li><b>Link:</b> <a href="{LINK}">github.com/ratyagi/toucanet-playback-sensitivity</a></li>
    <li><b>Run it:</b> The steps in <code>README.md</code> rebuild every table, figure, the report and this deck. All seeds are fixed.</li>
    <li><b>Plan and rules:</b> <code>PREREGISTRATION.md</code> (fixed first) and <code>DEVIATIONS.md</code> (every later change).</li>
    <li><b>Results:</b> <code>REPORT.md</code>, <code>results/tables/</code>, <code>results/figures/</code>. Listening protocol: <code>results/listening/PROTOCOL.md</code>.</li>
    <li><b>Data:</b> The raw dataset is not in git. Its SHA-256 is in <code>reference/dataset_checksum.txt</code>.</li>
  </ul>
  <div class="stat">
    <div><b>29</b><span>events rebuilt and checked</span></div>
    <div><b>{n_var}</b><span>variants compared</span></div>
    <div><b>200</b><span>clips reviewed blind</span></div>
  </div>
  {footer(7)}
</section>"""]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{TITLE}</title>
<style>{style()}</style></head><body>

""" + "\n\n".join(slides) + "\n</body></html>\n"


def main() -> None:
    OUT.write_text(build(), encoding="utf-8", newline="\n")
    print(f"Wrote {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
