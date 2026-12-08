# Playback Experiment: results and verdict

Status: final report for handover, December 2026. Hypotheses: the lead's `configs/hypotheses.json`.
Dataset SHA-256: `54a74d263b668adc2253eda261c1b1f532086d2671c94d3ccd467bb36e3a5aeb`. All numbers come from `results/tables/` via `src/make_report.py`.

## Question

Is the apparent acoustic response to simulated human presence a biological change in animal vocal activity, or the direct sound of the event itself (for human presence, the people the recorder hears)?

## Answer: The apparent response is the direct sound of the people, not a biological response

- **No biological response holds up.** All 7 variants are small (-0.58 to -0.34 calls per minute) and cross zero. The placebo test puts the observed value inside the range for random times. The count model shows activity already at 0.82 of baseline before time zero and no change from before to after (p = 0.50), so nothing starts at the event. Leaving out Audio_Moth_6 flips the sign.
- **Direct human sound is measured.** In a blind review, people were audible in 100 of 100 YAMNet-flagged clips and in 20 of 100 unflagged clips. In unflagged clips it peaks at 40% around -2 to +2 min and falls to 0% by +6 to +10 min: the pattern of people passing a recorder.
- **Together:** the one thing that reliably changes at a human-presence event is the sound of the humans. Nothing biological rises above it.
- **Limit:** a biological effect smaller than the test can detect (1.59 to 2.64 calls per minute) is not ruled out.
- This answer uses all the evidence, including the listening review, and was written after the results were known. See `DEVIATIONS.md`.

## Pre-registered verdict: Inconclusive

- Gate: variant 1 primary isolated call rate needs two-sided p < 0.05. Observed p = 0.64.
- There is no detectable original effect to attribute, so the other variants are descriptive.
- This is not evidence of no effect. The test cannot detect changes smaller than 1.59 to 2.64 calls per minute.

## Results

Primary test: call rate, isolated events, baseline-adjusted, random-intercept model by recorder.
Events: 29 (11 complete isolated, 11 complete overlapping, 7 incomplete). The primary model uses 10 of the 11 isolated events, because one has no usable baseline.

| Variant | Window | Events | Recorders | Estimate (calls/min) | 95% CI | p one-sided | p one-sided, Holm | p two-sided | Min. detectable |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0-60 min, 15-min bins | 10 | 6 | -0.41 | -2.11 to +1.29 | 0.32 | 0.64 | 0.64 | 1.70 |
| 2 | 15-60 min, 15-min bins | 9 | 6 | -0.48 | -2.60 to +1.64 | 0.33 | 0.66 | 0.66 | 2.12 |
| 2b | 20-60 min, 5-min bins | 11 | 6 | -0.58 | -2.17 to +1.01 | 0.24 | 0.48 | 0.48 | 1.59 |
| 3 | 30-60 min, 15-min bins | 8 | 6 | -0.54 | -3.18 to +2.11 | 0.34 | 0.69 | 0.69 | 2.64 |
| 4a | 0-60 min, 15-min bins, YAMNet clips removed | 10 | 6 | -0.34 | -2.05 to +1.37 | 0.35 | 0.69 | 0.69 | 1.71 |
| 4b | 15-60 min, 15-min bins, YAMNet clips removed | 9 | 6 | -0.47 | -2.60 to +1.67 | 0.33 | 0.67 | 0.67 | 2.14 |
| 4c | 20-60 min, 5-min bins, YAMNet clips removed | 11 | 6 | -0.58 | -2.17 to +1.01 | 0.24 | 0.48 | 0.48 | 1.59 |

![Primary estimate by variant](results/figures/fig_variants.png)

- 7 of 7 estimates are negative (-0.58 to -0.34). 7 of 7 intervals include zero. Events used per variant: `results/tables/event_counts.csv`.
- p one-sided: the drop hypothesis, unadjusted. p one-sided, Holm: adjusted across the two outcomes (call rate, taxa count). p two-sided: unadjusted, and the one the gate uses, because the design document states changes in either direction.
- Secondary outcome, taxa count: estimates -0.08 to +0.40 taxa, smallest p = 0.48. Full table: `results/tables/results_table.csv`.

## Exploratory checks (not part of the verdict)

- **The sign depends on how missing baselines are handled.** Without baseline adjustment the variant 1 estimate is +0.68 (p = 0.28, 11 events). Using only complete windows it is +0.53 (p = 0.63, 5 events).
- **Placebo-in-time, 5 events on 4 recorders.** Variant 1 observed +0.47, placebo 95% range -1.36 to +0.47, two-sided p = 0.054. Variant 2: p = 0.010. 6 of 7 variants have p < 0.05, all on the same events. After Holm adjustment across variants, 0 of 7.
  - The direction is an increase. The one-sided test for a drop gives p = 0.97, so it gives no support for a drop.
  - The placebo null is not centered on zero (median -0.31), so comparing with zero would be the wrong test.
- **Count model (negative binomial, window 0 to 60).** Post window against clean baseline bins: rate ratio 0.64 (0.42 to 0.96), p = 0.032 with recorder-day clusters, p = 0.162 with recorder and date clustered two ways. The pre window is already 0.82 of baseline. Post against pre, the primary design: 0.77 (p = 0.50). The post-against-pre readout was added after the first result.
- **Leave-own-day-out baseline.** Variant 1 -0.50 (p = 0.61) against -0.41 with the reference baseline. Variant 2 -0.64 against -0.48. The gate still fails.
- **Leave-one-recorder-out.** Omitting Audio_Moth_6 flips the sign of the estimate (flagged in 2 of 12 refits). No omission brings p below 0.05 (smallest 0.13).
- **By recorder (variant 1).** Audio_Moth_1 to 4 average +0.66 (5 events). Audio_Moth_5 and 6 average -1.91 (5 events). These two recorders have no presence-free days, so their baselines are thin.
- **YAMNet detection split (descriptive).** Mean contrast -0.36 for the 22 events with a detection and -0.32 for the 7 without. The split is confounded with recorder.
- **Listening review (descriptive, one reviewer, 200 clips).** YAMNet-positive clips: 100 of 100 had audible human presence (95% interval 0.96 to 1.00). YAMNet-negative clips: 20 of 100 did (18% weighted to the pool, 31% if the 11 unsure clips count). Share audible in the unflagged clips by position: -10 to -6 min 5%, -6 to -2 min 30%, -2 to +2 min 40%, +2 to +6 min 25%, +6 to +10 min 0%. It is highest at -2 to +2 min.
  - YAMNet flags are reliable here, but it misses audible human sound. Variants 4a to 4c remove only flagged clips, so they can still contain direct sound.
  - Scope: on-trail events, clips with no overlapping simulated sound. Excluded: 2,400 clips overlapping a vehicle, gunshot or chainsaw (63 of 167 YAMNet-positive on-trail clips among them) and the 2 off-trail events. The positive sample is 100 of 104 eligible clips, nearly a census, with 75 of the 104 from Audio_Moth_6 and none from Audio_Moth_3. The reviewer is the experiment owner, so the review is not independent. Protocol: `results/listening/PROTOCOL.md`.

Figures: `results/figures/fig_placebo.png`, `fig_leave_one_recorder_out.png`, `fig_count_model.png`.

## Limitations

- Only 5 days of recording, so time-of-day baselines rest on few days.
- Audio_Moth_5 and 6 hold 16 of 29 events and have no strict placebo controls.
- 7 of 29 events have an incomplete -3 h to +12 h path.
- YAMNet non-detection does not prove the event was inaudible: the listening review found audible human sound in 20 of 100 unflagged clips.
- The listening review has one reviewer (the experiment owner) and covers only clips with no overlapping simulated sound.
- The dataset labels the 2 off-trail events from 0 to +5 minutes, while the lead's assumed interval is 600 seconds either side. No result depends on it. Question open with the lead.
- Clustered standard errors are unstable with 6 recorders and 5 dates: the count-model p-value is 0.03 or 0.16 depending on how the clusters are drawn.
- 31 of 72 model fits used the optimizer fallback, and one had no valid standard error.
- Time zero is the moment the simulation event took place (confirmed by the lead, November 19, 2026). Each event is tied to one 3-second clip, so its timing is accurate to about one clip. Windows are described as minutes after time zero, not as after playback, because no sound was played for human presence.

## Recommendation

- **No-go for using the disturbance signal as an ecological-response label.** It does not show animals reacting to people.
- **Go for using it as a human-presence label.** YAMNet flags were correct in 100 of 100 clips. It misses audible people in about 18% of unflagged clips near events, and this miss rate should be stated wherever the label is used.
- Any future analysis of animal response near human events should remove the whole window where people are audible (here up to +6 min), not only YAMNet-flagged clips.

## For the December decision

- Carry forward: the disturbance signal measures human presence, not an ecological response.
- What could still change the biological part: recordings on days without simulated events at the Audio_Moth_5 and 6 sites, and more isolated events, so a smaller effect could be detected.

## Reproducibility

- Steps 1 to 14 in `README.md` regenerate every table and figure. Seeds are fixed.
- Choices were fixed in `PREREGISTRATION.md` before the analysis. Every later change is in `DEVIATIONS.md`.
