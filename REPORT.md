# Cutglance evaluation

## Phase 0

The answers and criteria were committed in b3f663e before running the skill. Each input went to a fresh Devin session configured for GPT-6.3 Astra (Preview). Each reviewer received a zip of the skill and one video. No tests, answers, source repo, scores or hints went with them. The reviewers inspected contact sheets, read review.json and returned their JSON. Times in seconds are reviewer-reported wall time from scan through validation, excluding setup and later rendering. I graded the validated notes against the locked criteria. The grader knew the answers.

All three synthetic recordings use the same Fieldwork finance UI with different timings. They test four visible state changes. B has an embedded timed text track matching its offline TTS narration. The mixer flag measures sustained loudness, so it indicates risk of masking speech. The reviewers had text and levels, without listening to the mix. The two real inputs were [VS Code Copilot Edits](https://code.visualstudio.com/assets/updates/1_95/copilot-edits-hero.mp4) and [Liquid Glass](https://github.com/weihdong/liquid-glass/blob/main/assets/demo.mp4), used exclusively for this evaluation.

### Attempt 1 · b4e032c

| Input | Frames | Seconds | Matching picks (s) | Planted issues (s) | Generic |
|---|---:|---:|---|---|---:|
| A | 51 | 26.98 | 14, 49, 78, 111 | 22, 35, 88 | 0 |
| B | 34 | 33.97 | 10, 37, 69, 108 | 53.9, 86 | 0 |
| C | 30 | 27.68 | 18, 47, 81, 114 | 5 extra | 0 |
| Copilot Edits | 60 | 30.953 | — | — | 0 |
| Liquid Glass | 23 | 22.262 | — | — | 0 |

Picks passed with 4/4 each and no spinner. Problems failed despite 5/5 hits. C got five problem notes about holds and an unconfirmed copy action. Even though the observations were specific, I conservatively scored all five as false positives on the clean input. The real reviews distinguished two index.ts paths and the glass rim distorting colored dots.

### Attempt 2 · 9648bdd

Raised the bar for problems. Ask for observable obstacles, combine repetitions, omit pacing preferences and accept clean footage. Increased the change floor from 0.4% to 0.6% to avoid spending so many frames on small motion.

| Input | Frames | Seconds | Matching picks (s) | Planted issues (s) | Generic |
|---|---:|---:|---|---|---:|
| A | 28 | 23.00 | 14, 49, 78, 111 | 22, 35, 88 | 0 |
| B | 34 | 24.05 | 10, 37, 69, 108 | 53.9, 86 | 0 |
| C | 30 | 21.06 | 18, 47, 81, 114 | 0 extra | 0 |
| Copilot Edits | 58 | 19.54 | — | — | 0 |
| Liquid Glass | 23 | 15.56 | — | — | 0 |

The B reviewer lost its timer and viewed the same 34 frames twice (68 total). Copilot Edits restarted its timer before viewing frames. First-pass durations are unknown. The table uses the timed passes. Neither reviewer received feedback between passes.

Both gates passed. Each demo got its four result anchors plus a setup pick. The spinner was never selected. The scanner marked A's 22–30 s freeze and B's 53.9–64.1 s loud passage. The reviewer called out A's spinner and tiny ledger, plus B's mismatched Export instruction and the loud passage. Together they cover 5/5 problems. C got zero problem notes. The two real reviews flagged a two-line contact request and a glass lens obscuring drag instructions. All seven and five notes respectively cited specific content. Ship both kinds of notes and the cut.
