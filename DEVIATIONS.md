# Deviations and clarifications

Changes to, or implementation choices within, `PREREGISTRATION.md` after it was committed. Each entry records the date, what was decided, why, and whether any variant results had been seen.

## 2026-11-05: Event population fixed from the unfiltered analysis (clarification)

- Pre-registration text: events with an incomplete path are excluded, and counts are reported for every variant.
- Clarification: membership of the isolated, overlapping, and incomplete groups is determined once, from variant 1 (unfiltered, 15-minute bins), and held fixed for every variant.
- Reason: the YAMNet filter and 5-minute bins can remove whole bins, which would drop events from the path-completeness rule for reasons unrelated to the research question.
- Per-variant usable events, recorders, and clips are still reported.
- Variant results seen when written: none (only the reference estimate, reproduced in Week 1).

## 2026-11-05: Definition of the detection exclusion tail (clarification)

- Pre-registration text: clips with `Human Activity != "no"`, together with clips recorded during the following five minutes.
- Clarification: a clip is excluded if it is YAMNet-positive, or if its timestamp is within 300 seconds after a YAMNet-positive clip from the same recorder.
- The rule is applied to every clip in the dataset (events, baseline, and placebo candidates alike).
- Variant results seen when written: none.

## 2026-11-05: Two exploratory analyses added after variant results were seen

- What: (1) a complete-window analysis, using only events whose pre and post windows have a usable baseline in every bin; (2) a raw pre/post contrast with no baseline adjustment (the design document's comparison of mean activity with the preceding 60 minutes), using all observed bins.
- Why: a coverage diagnostic showed that for Audio_Moth_5 and Audio_Moth_6, post-onset bins often have no usable baseline, because an event occurs around the same time of day on every recorded day. The baseline-adjusted contrast for those events rests on 0 to 2 bins.
- Status: post hoc and exploratory. Not part of the decision rules. Reported next to all other results, labeled by the `method` column.
- Caution: the raw contrast is confounded by the normal rise and fall of activity around dawn and dusk, when most events were staged.
- Variant results seen when written: yes, all six primary variants (all non-significant, two-sided p from 0.48 to 0.69). The motivation was data coverage, not the size or direction of any estimate.

## 2026-11-05: Placebo implementation choices (clarifications, recorded after the first placebo run)

- Written after the first run of `src/run_placebos.py`. The code defining these choices was written before any placebo result was seen.
- Matched clip positions: a clip's position is its time since the start of its bin, in 3-second steps. The positions removed by the YAMNet filter in a real event window (from the pre-window start to the post-window end) are removed from every placebo candidate window for that event, in addition to any clips the filter removes there itself.
- Placebo draws use the reference seed (20251002) and the reference draw order, once per analysis group (isolated, overlapping), so strict-pool results for variant 1 match the lead's code exactly.
- Two-sided empirical p = min(1, 2 x the smaller of the one-sided empirical p-values).
- Placebo tests cover only events that have at least one candidate. Audio_Moth_5 and Audio_Moth_6 isolated events have none under either pool.
- Placebo results are not part of the pre-registered gate. They enter the decision rules only through the "biological response" criterion after the gate is passed.

## Week 4: decision script (`src/decision.py`)

- The rules are implemented exactly as written in `PREREGISTRATION.md`. Two points the text left open were fixed in code before the script was run on the real tables:
  - The "variant 2 outside the 95% placebo range" check compares the variant 2 model estimate with the strict-pool null range (2.5th to 97.5th percentile). The model estimate uses all isolated events; the placebo uses only events with a candidate day, so the two are on different event sets. The script reports both and the placebo event count, and the criterion is only reached if the gate passes.
  - When no placebo exists for variant 2, the biological-response verdict rests on consistency alone and says so in the output.
- On the real tables the gate fails (variant 1 two-sided p = 0.64), so the verdict is inconclusive and this branch is not reached.
- Review after the first run found two gaps, both corrected before commit:
  - The plan lists a mixed-effects **count** model (log recorded minutes as offset) as the secondary cross-check. Weeks 2 to 4 only fit linear mixed models on the baseline-adjusted deviation, so that item is not complete and is unchecked in the README. A count model on 6 recorders would need a choice (for example a Poisson GLMM or a clustered Poisson GEE, whose standard errors are unreliable with so few clusters) and is not pre-registered. It is left as an open decision.
  - `decision_summary.csv` did not say the results come from the reconstructed draft hypotheses file, which `PREREGISTRATION.md` requires. A `hypotheses_source` column now carries that label.
- Fit note: 31 of 72 model fits needed the Powell optimizer fallback (`fit_method = mixedlm_powell`), and one had no valid standard error. This is the lead's fitting code, unchanged.

## Week 5: diagnostics and listening sample

- The pre-registration does not say which simulation clips form the listening pool. Fixed before the draw: clips of "Human Presence on Trail" events (labeled window -600 to +600 s, so five 4-minute strata fit exactly) that carry no other simulated component. The two off-trail events (0 to +5 min) cannot fill five 4-minute strata and are left out.
- Clips that overlap a vehicle, gunshot, or chainsaw component are excluded (2,400 clips), so the reviewer judges playback and not another simulated sound. This also removes 63 of the 167 YAMNet-positive on-trail clips, which co-occur with another component (YAMNet may be reacting to that sound).
- Consequence: the positive pool has 104 clips, so the sample of 100 is almost a census. 75 of the 104 come from Audio_Moth_6 and none from Audio_Moth_3, so the positive side cannot be balanced across recorders. Negatives are balanced by position (20 per stratum) and spread across recorders in proportion to their clips.
- Allocation across recorders is proportional (largest remainder). Seed 20251002.
- Figures count YAMNet-positive clips in every clip of a bin, labeled or not. `has_yamnet_detection` (22 vs 7) counts only labeled simulation clips, so an event can be "none in labeled clips" and still show a bar from ordinary clips.
- The 22 vs 7 split is shown for variants 1 and 2 only, as descriptive tables with no test. Events without a contrast (incomplete paths or no baseline) are listed with an empty contrast.
- Review of the Week 5 work found three gaps, fixed before commit (the drawn sample did not change, only a `weight` column was added):
  - The +2 to +6 min position stratum has only 324 usable negative clips, against 1,672 to 2,160 in the others, because other simulated sounds overlap that part of the window. Equal sampling (20 per stratum) therefore samples it about six times more heavily. Per-stratum audibility rates are unaffected, but an overall rate must be weighted. The key now carries an inverse sampling-fraction `weight`, and `analyze_listening.py` reports `share_yes_pool_weighted`. The Wilson interval belongs to the unweighted share only.
  - The pool therefore describes clips with no overlapping simulated sound. Audibility estimates do not transfer to the overlapped clips that were excluded.
  - The 22-vs-7 split is confounded with recorder: all 8 Audio_Moth_6 events and all 3 Audio_Moth_2 events have a detection, while 4 of the 7 events without one are on Audio_Moth_5. A recorder table (`yamnet_split_by_recorder.csv`) and an all-events row (`analysis = all_events`) were added so the 22 vs 7 is visible directly. It stays descriptive.

## Week 4 addendum: secondary count model (specification fixed before fitting)

Written and committed before any count model was run. The plan lists a count model with a recorded-minutes offset as the secondary cross-check. Weeks 2 to 4 only fit linear models, so this closes that gap. It is exploratory and cannot change the verdict, which stays with the pre-registered call-rate model.

**Specification (one model per window, no alternatives)**
- Data: the 15-minute bins from `results/intermediate/bin_descriptors.csv` (detection count, recorded minutes, time-of-day bin, date, event-contamination flag).
- Outcome: detection count per bin.
- Rows: bins of the 10 primary isolated events with a usable contrast in variant 1, plus all clean bins (no simulated component from -10 to +60 min) as the baseline.
- Terms: recorder fixed effects, time-of-day harmonics (24 h and 12 h sine and cosine), a pre-window indicator (-60 to 0 min), a post-window indicator.
- Family: negative binomial (NB2), log link, offset = log(recorded minutes), dispersion estimated by maximum likelihood.
- Standard errors: clustered by recorder and date.
- Effect: rate ratio for the post-window indicator, with 95% interval, two-sided p, and the rate-ratio detectable at that standard error.
- Windows: 0 to 60 min (variant 1) and 15 to 60 min (variant 2). No other windows.

**Why this and not a random-intercept count model**
- The pinned statsmodels has no negative binomial mixed model, and 6 recorders are too few to estimate a random effect well. Recorder fixed effects with clustered standard errors are the stable equivalent.
- Time-of-day harmonics and clean baseline bins play the role of the recorder-by-time-of-day baseline in the linear model. Without them, a raw pre/post count comparison would confound response with the daily cycle.

**Rules for reporting**
- If a fit does not converge, it is reported as not estimable. No other family, window, or terms are tried afterward.
- Both fits are reported whether or not they agree with the linear model.
- The README item stays unchecked until the result is committed.

## Week 6 addendum: leakage and robustness checks (specification fixed before running)

Written and committed before either check was run. Both are exploratory sensitivity checks of the primary test. Neither can change the verdict, which stays with the pre-registered gate.

**Check A: leave-own-day-out baseline**
- Reason: the reference baseline is the median of all clean bins for the same recorder and time of day. That includes the event's own pre-window bins. With 5 days of recording, the event's own day can be one of at most 5 baseline values, so its pre-window residuals are shrunk toward zero.
- Method: for every bin, the baseline excludes clean bins of the same recorder and time of day that fall on the same calendar date as the bin. Everything else is unchanged: clean-bin definition, 15-minute bins, contrast definition, event set, and the lead's mixed model.
- Windows: variant 1 (0 to 60 min) and variant 2 (15 to 60 min).
- Bins left without any baseline are dropped, as in the reference method. The number of events with a usable contrast is reported next to the estimate.
- Output: estimate, standard error, two-sided p, events, next to the primary result.

**Check B: leave-one-recorder-out (the experiment's LODO analog)**
- Reason: recorders are the sites. The result should not depend on one of them.
- Method: refit the primary isolated call-rate model with each of the 6 recorders omitted in turn, for variants 1 and 2. Same model, same code.
- A recorder is flagged influential if omitting it flips the sign of the estimate or moves the two-sided p across 0.05.
- Output: estimate, standard error, two-sided p, and events for each omitted recorder, plus the range of estimates.
- A fit that fails is reported as not estimable.

**Recommendation section in `REPORT.md`**
- The mapping from verdict to action is written after the verdict (inconclusive) was known, and the report says so.
  - Biological response: go, the disturbance signal can be used as a label.
  - Direct contamination: no-go until the labels are cleaned.
  - Mixed or inconclusive: hold, the signal is unvalidated and clean-baseline data is needed first.
- The mapping is a recommendation for this experiment's scope. The team's December go/no-go on the embedding paradigm is a separate decision.

**Not adjusted**
- No multiplicity correction across variants. The gate is a single test, so the verdict is unaffected.

## 2026-11-19: Lead's hypotheses.json adopted

- The lead's `hypotheses.json` (received November 12, 2026) was added unmodified as `configs/hypotheses.json`. Its SHA-256 is in `reference/PROVENANCE.md`.
- It differs from our reconstructed draft only by added metadata (`version`, `contrast`, and a description for each hypothesis). Bin size, both windows, both outcomes, and the one-sided direction are identical (`tests/test_configs.py`).
- Check: the lead's placebo script was rerun on his file and compared with the run on our draft, using `src/compare_runs.py`. All 10 CSV and Markdown outputs are identical (run on Windows, November 19, 2026).
- Consequence: no result changed. The DRAFT label was removed from `decision_summary.csv` and `REPORT.md`. `configs/hypotheses_draft.json` stays in the repository for the record, marked superseded in `reference/PROVENANCE.md`.
- Variant results seen when written: yes, all of them. The check concerns only whether the input file changes any output.

## 2026-11-19: Terminology after the field team's description of simulation events

- Source: the field team's description relayed by Daan on November 12, 2026, and passed on by Rashi. The lead has not yet confirmed it.
- Content: events were logged in the DeepData Capture app with a single timestamp. Time zero is the moment the simulation event took place. For human presence (on and off trail), real people were present and no sound was played, with effects assumed from 600 s before to 600 s after. For anthropogenic sound events, a sound was played at time zero, with effects assumed up to 300 s after.
- `PREREGISTRATION.md` is not edited, because it is fixed after its commit. Read its "post-playback" and "playback interval" as "after the labeled interval" and "labeled interval (-10 to +10 minutes around time zero)".
- The pending item in `PREREGISTRATION.md` ("reading the onset as the midpoint of that window") is superseded: for human-presence events time zero is the logged moment, and the labeled interval is the assumed exposure interval.
- Variants 2, 2b, 3, 4b (15 to 60 and later) start after the labeled interval ends (+10 minutes). Variants 1 and 4a (0 to 60) overlap it.
- For human-presence events, the "direct sound" hypothesis means the recorder hears the people themselves, not played sound. For anthropogenic sound events, it means the played sound.
- Variant and config names keep "post_playback" so results stay traceable to earlier commits.
- Open question for the lead: the dataset labels the 2 off-trail events only from 0 to +5 minutes, while the description assumes the same 600 s before and after as for on-trail events.
- Variant results seen when written: yes.

## 2026-11-19: Provenance and event-group names

- `src/lead/PROVENANCE.md` and `reference/PROVENANCE.md` record the origin, SHA-256, and modification status of the lead's scripts and the reference inputs. `tests/test_provenance.py` recomputes them. This meets the lead's condition for keeping his scripts.
- Event groups are described everywhere as 11 complete isolated, 11 complete overlapping, and 7 incomplete. The primary model uses 10 of the 11 isolated events. `PREREGISTRATION.md` uses "isolated", "overlapping", and "incomplete" with the same meaning. The progress deck in `docs/` still uses the old wording and is rebuilt in Week 11.

## 2026-11-19: Week 8 addendum: variant 4c and p-value labels (specification fixed before running)

Written and committed before variant 4c was run. Responds to the lead's feedback of November 12, 2026.

**Variant 4c: the exact 20 to 60 minute, YAMNet-excluded analysis**
- Reason: the design document asks for 5-minute bins, a 20 to 60 minute window, and YAMNet-positive clips removed. Variant 4b used 15-minute bins and a 15 to 60 minute window as a substitution. 4c removes the substitution.
- Config: `configs/variants/v4c_post_playback_5min_excluded.json`. Same as `v2b_post_playback_5min` (5-minute bins, pre window -60 to 0, post window 20 to 60) with `exclude_yamnet: true` and `yamnet_tail_seconds: 300`, as in 4a and 4b.
- Everything else is unchanged: clean-bin definition, baseline, contrast, event set, lead's mixed model, both outcomes, one-sided direction.
- Placebo: same procedure as the other variants (1,000 draws, seed 20251002, strict and relaxed pools, position-matched drops).
- 4b stays in the repository and in the tables. It is no longer described as the exact design-document analysis.

**Decision rule**
- 4c is a sixth comparison variant. The rule text changes from "all five" to "all six" and from "at least two of the five" to "at least two of the six". The thresholds are otherwise unchanged.
- The gate is variant 1 only. It fails (two-sided p = 0.637), so the verdict cannot change by adding 4c. The change only matters if the gate passes in later data.
- The contamination threshold stays at two variants. With six compared variants instead of five, two small or reversed estimates are slightly easier to reach by chance. This is disclosed for the lead.
- `PREREGISTRATION.md` still says "five". It is not edited. Read it as six from this entry on.
- Variant results seen when written: yes for variants 1 to 4b, no for 4c.

**P-value reporting**
- Each result row shows the one-sided p (the hypothesis: a drop) and the two-sided p (the gate) side by side.
- Adjusted and unadjusted are labeled in separate columns.
  - Holm adjustment: across the two outcomes (call rate and taxa count) within one variant.
  - Placebo p-values: unadjusted per variant, plus Holm across variants.
- The gate uses the unadjusted two-sided p of the primary outcome in variant 1. It is a single pre-specified test.
- The one-sided and two-sided tests were already fixed in `PREREGISTRATION.md`: the reference test is one-sided (drop), and two-sided p-values are used in the decision rules because the design document states its hypotheses as changes in either direction. `REPORT.md` now states both and says which one the gate uses. This is a reporting change. The gate is unchanged.
- Holm adjustment across the two outcomes was already pre-registered. The change is that the adjusted p is now shown next to the unadjusted p. Holm across variants for the placebo p-values is new and exploratory.

**Event-count table**
- New table `results/tables/event_counts.csv`: the 29 events by group (11 complete isolated, 11 complete overlapping, 7 incomplete), and usable events per variant with the reason each event is dropped (no baseline, incomplete, overlapping).

## 2026-11-19: No second reviewer for the listening review

- The lead's feedback of November 12 asked for an independent second person to review a subset "if feasible".
- Decision, agreed with the lead on November 19, 2026: the experiment owner reviews all 200 clips alone. There is no second rater, so no agreement or kappa is reported.
- Consequence: the listening result is single-rater and not independent. `results/listening/PROTOCOL.md` already names the owner as reviewer. The report states this limit. Blinding to the YAMNet label and the clip position is kept.
- The listening review is descriptive and cannot change the verdict.

## 2026-11-19: Week 8 results as run

- Variant 4c was run with the committed spec. Primary isolated call rate: -0.58 calls per minute, 11 events, 6 recorders, two-sided p = 0.475, one-sided p = 0.238.
- It is almost the same as variant 2b (-0.58, p = 0.476, 11 events). Removing the YAMNet clips changes few values because they are 0.9% of all clips.
- Rerun check: the other six variants give identical rows in `variant_results.csv` and `placebo_results.csv` to the committed tables (largest difference 0.0).
- The verdict is unchanged: inconclusive, gate p = 0.637.
- Placebo-in-time for 4c: 5 events, observed +0.40, two-sided p = 0.040 unadjusted. After Holm across the 7 variants, no variant is below 0.05 (smallest 0.070). Exploratory.

## 2026-11-19: Week 9 clarification before running: clustering of the count model

- The Week 4 addendum says standard errors are "clustered by recorder and date". It does not say whether this means two-way clustering or recorder-by-date clusters.
- Found on simulated data, before any real fit: two-way clustering gives no valid standard error (negative covariance) with 6 recorders and 5 dates, even when the simulated data have no clustering at all.
- Fixed before the real run:
  - Primary standard error: clustered by recorder-day (each recorder on each date is one cluster, 30 clusters).
  - The literal two-way version is also reported next to it. If its covariance is not positive, it is reported as not estimable.
- Everything else in the Week 4 addendum is unchanged: NB2, log link, recorded-minutes offset, recorder fixed effects, 24 h and 12 h harmonics, pre and post indicators, windows 0 to 60 and 15 to 60.
- Implementation choices, also fixed before the real run:
  - The same 10 events (primary isolated, usable variant 1 contrast) are used for both windows.
  - For the 15 to 60 window, the bin from 0 to 15 minutes is in neither window and is left out.
  - A bin in an event window keeps its window role and is not also used as a baseline bin.
- Variant results seen when written: yes for variants 1 to 4c. The count model and the two baseline checks have not been run on the real data.

## 2026-11-19: Lead's confirmation of `Sim Relative Time`

- Source: the lead's written answer, received November 19, 2026.
- Content: relative time was not collected in the field. Griffin's team added it during data processing. Events were logged in the DeepData Capture app with a single timestamp, so each links to one 3-second clip. Time zero is the moment the simulation event took place. For human presence, on trail and off trail, effects are assumed from 600 s before to 600 s after. For introduced anthropogenic sound, effects are assumed up to 300 s after.
- This matches the description in the November 19 terminology entry. The "lead has not yet confirmed" statements are now out of date. No analysis changes.
- Wording kept: windows are "after time zero", not "post-playback", because no sound was played for human presence.
- Off-trail events: the assumed interval is now confirmed as 600 s either side, the same as on trail. The dataset still labels the 2 off-trail events only from 0 to +5 minutes. The analysis uses the same 10-minute contamination buffer for every presence event, so no result depends on the labeled span. The 2 events stay out of the listening pool, which is already drawn. Open for the lead: whether to add them.
- Consequence for precision: event timing is known to about one 3-second clip.

## 2026-11-19: Week 9 first run and one readout added after seeing it

First real run of `src/robustness.py` (exploratory, none of it can change the verdict):

- **Count model, post window against clean baseline bins (as specified):**
  - Window 0 to 60: rate ratio 0.64 (95% interval 0.42 to 0.96), p = 0.032 with recorder-day clusters, p = 0.162 with the literal two-way clustering.
  - Window 15 to 60: rate ratio 0.67 (0.44 to 1.01), p = 0.057 recorder-day, p = 0.186 two-way.
  - 28 recorder-day clusters. The two clusterings disagree about significance, so the result depends on a clustering choice that 6 recorders and 5 dates cannot settle.
  - Unlike on simulated data, the two-way covariance was valid on the real data. The Week 9 clarification chose recorder-day as the main standard error before this was known. Both are reported.
- **Leave-own-day-out baseline:**
  - Variant 1: -0.50 (p = 0.61) against -0.41 (p = 0.64) with the reference baseline.
  - Variant 2: -0.64 (p = 0.60) against -0.48 (p = 0.66).
  - Leaving the event's own day out makes the estimates a little larger. The gate still fails.
- **Leave-one-recorder-out:**
  - Omitting Audio_Moth_6 (8 events) flips the sign in both variants (variant 1: +0.01, variant 2: +0.10). It is the only recorder flagged influential.
  - Omitting Audio_Moth_3 moves both estimates to about zero (-0.04, -0.08) without flipping the sign.
  - No omission brings the two-sided p below 0.05 (smallest 0.13).

**Added after seeing the count-model result (not in the Week 4 addendum):**
- The specified effect compares the post window with clean baseline bins. The pre window can also differ from the baseline, and the primary test compares post with pre.
- `fit_count_model` now also reports the pre-window rate ratio and the post over pre rate ratio, with both clusterings. This is the count-model counterpart of the primary contrast.
- Result: pre against baseline is already 0.82, and post over pre is 0.77 (p = 0.50 recorder-day, 0.58 two-way) for window 0 to 60, and 0.81 (p = 0.59, 0.65) for window 15 to 60.
- Reading: the lower post rate against baseline is mostly a lower rate over the whole event period, not a drop after time zero. Against the pre window there is no detectable change, which agrees with the linear model.
- This readout was chosen after the first result, so it is labeled as such in the report. The specified post-against-baseline effect stays reported.

## 2026-12-08: Listening review done, rubric wording clarified after the fact

- The blind review of the 200 clips was done by the experiment owner alone, with the key closed until the sheet was complete. Sheet: `results/listening/review_sheet_completed.csv` (120 yes, 69 no, 11 unsure). `src/analyze_listening.py` was run once on it, unchanged.
- The planned rubric change for presence events (audible sound made by people who were present) was not made before listening. The review ran with the original wording ("simulated human presence is clearly audible"). The clarification is recorded in `PROTOCOL.md` as written after the review. It does not change any answer.
- Exclusions and sampling weights are now documented in `PROTOCOL.md`. No number changed.
- The result stays descriptive and cannot change the verdict.

## 2026-12-08: Week 11 specification (final report, written before regenerating it)

- `src/make_report.py` now also reads `results/tables/listening_summary.csv`. The report states the listening numbers from that table only, with the single-reviewer limit and the scope (on-trail clips with no overlapping simulated sound).
- Recommendation mapping, written after the verdict was known (the verdict is inconclusive): inconclusive or mixed verdict gives **hold**; biological response gives go; direct contamination gives no-go. It covers this experiment only, not the December decision. For hold the report says: do not treat the disturbance signal as a clean ecological label, do not reject it either, collect the data listed under "To resolve it", then rerun.
- Reading of the listening result in the report: YAMNet flags are reliable in the pool, but YAMNet misses audible human sound in unflagged clips, most often near time zero. Variants 4a to 4c remove only flagged clips, so they can still contain direct sound. This is descriptive and does not enter the decision rules.
- Limitations list: adds the single reviewer and the off-trail window label. The YAMNet limitation now cites the listening result.
- Status line changes from "working draft" to final report for handover. The statement that the result does not yet support a biological-versus-direct-sound conclusion stays.
- `tests/test_report.py` is updated for these changes (status wording, listening line, recommendation, one-page limit raised from 90 to 110 lines).

## 2026-12-08: Final interpretation and recommendation (written after all results were known)

- The pre-registered verdict stays **inconclusive**. `src/decision.py` and its rules are unchanged. This entry adds an interpretation on top of the verdict, using all the evidence, including the listening review that came after the gate was fixed.
- Conclusion: the apparent acoustic response at human-presence events is best explained by the direct sound of the people, not by a biological change in animal vocal activity.
- Evidence for "no biological response": all 7 variants are small and cross zero; the placebo test puts the observed value inside the range for random times; the count model shows the rate already below baseline before time zero (pre 0.82) and no change from pre to post (p = 0.50); leaving out Audio_Moth_6 flips the sign.
- Evidence for "direct sound": the blind listening review heard people in 100 of 100 YAMNet-flagged clips and in 20 of 100 unflagged clips, with a peak near time zero and none after +6 minutes, the pattern expected from people passing a recorder.
- Limit kept in every statement: a biological effect smaller than the test can detect (about 1.6 to 2.6 calls per minute) is not ruled out.
- Recommendation changes from "hold" (2026-12-08 Week 11 entry) to: **no-go** for using the disturbance signal as an ecological-response label; **go** for using it as a human-presence label, with YAMNet's measured miss rate near events stated.
- Applies to `REPORT.md`, the final deck and the README status. Tests are updated to match.
