# Blind listening review: protocol

Purpose: estimate how often YAMNet misses audible playback, and where in the labeled window playback is audible. Descriptive. It does not enter the decision rules.

## Reviewer
- Reviewer: the experiment owner. This is weaker than an independent reviewer, so the report states it. Blinding is kept on the two things that could bias the call: each clip's YAMNet label and its position in the window.

## Before listening
- Do not open `sample_key.csv` until the sheet is complete.
- Make the neutral folder: `python src/prepare_listening_audio.py --audio-dir <wav folder> --output-dir <review folder>`. Clips become L001.wav to L200.wav, in random order.
- Use headphones, the same volume, one quiet sitting if possible.

## For each clip
- Listen up to twice. Do not look at the spectrogram.
- Fill `audible` in `review_sheet.csv` with one of:
  - `yes`: simulated human presence is clearly audible (voice, footsteps, equipment).
  - `unsure`: something may be human-made but it could be wind, insects, or noise.
  - `no`: nothing human-made.
- Use `notes` for anything unusual (another sound source, clipping, silence).

## After listening
- Save the completed sheet as `results/listening/review_sheet_completed.csv`. Do not edit answers after the summary has been seen.
- Run `python src/analyze_listening.py --sheet results/listening/review_sheet_completed.csv`.
- Commit the completed sheet and `results/tables/listening_summary.csv`, then rerun `src/make_report.py`.

## Pool, exclusions and weights (added December 8, 2026; fixed before the draw, see DEVIATIONS.md, Week 5)
- Pool: clips of "Human Presence on Trail" events with no other simulated component, labeled window -600 to +600 s.
- Excluded: 2,400 clips that overlap a vehicle, gunshot or chainsaw component. This removes 63 of the 167 YAMNet-positive on-trail clips, which may be YAMNet reacting to the other sound.
- Excluded: the 2 off-trail events. Their labeled window (0 to +5 min) cannot fill five 4-minute strata. Not in the pool, so not reviewed.
- Positives: 100 of the 104 eligible clips, so the sample is nearly a census. 75 of the 104 are from Audio_Moth_6 and none from Audio_Moth_3. The positive side cannot be balanced across recorders.
- Negatives: 100 clips, 20 in each of five 4-minute position strata, spread across recorders in proportion to their clips. Seed 20251002.
- Weights: each clip carries the inverse sampling fraction of its cell, so overall rates can be weighted back to the pool. The +2 to +6 min stratum has only 324 usable negatives (others 1,672 to 2,160), so it was sampled about six times more heavily. Use `share_yes_pool_weighted` for overall rates. The Wilson interval belongs to the unweighted share only.
- Scope: results describe clips with no overlapping simulated sound, on-trail events only. They do not transfer to the excluded clips.

## As run (December 8, 2026)
- Reviewer: the experiment owner alone, agreed with the lead on November 19. The review is single-rater and not independent. Blinding to the YAMNet label and the clip position was kept, and the key was not opened until the sheet was complete.
- Rubric wording: not changed before the review. For human presence no sound was played, so "yes" means audible sound made by people who were present (voices, footsteps, equipment), as the reviewer's notes record. This line is a clarification written after the review, not a change to what was done.
- Sheet: `review_sheet_completed.csv`, 200 rows: 120 yes, 69 no, 11 unsure.
- Analysis: `python src/analyze_listening.py --sheet results/listening/review_sheet_completed.csv`, output `results/tables/listening_summary.csv`. "Unsure" is reported separately, never merged.
- The result is descriptive and does not enter the decision rules.
