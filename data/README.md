# Data

All paths in the code are relative to the repository root (for example `data/Matched_Pairs.csv`).
See the root [README](../README.md) for the script that produces each file.

## Inputs (collected)

| File | Contents |
|---|---|
| `Participants.csv`, `Participants_WithID.csv` | All 88 Derby appearances, 2015–2026 (no Derby in 2020), with MLBAM IDs |
| `ID_Crosswalk.csv` | Player IDs across Statcast, FanGraphs, and Baseball-Reference (from `crosswalk_lookup.py`) |
| `Savant_Batted_Ball.csv` | Participants' half-season Statcast metrics and plate appearances (from `savant_pull.py`) |
| `FanGraphs_Batted_Ball_Splits*.csv` | FanGraphs batted-ball splits by half for participants (`_WithID`) and controls (`_Controls`) |
| `fangraphs_exports/` | FanGraphs Splits Leaderboard copies, one per season and half (entered by hand) |
| `manual_pull_checklist.csv` | Manual home-run direction coding used to validate the automated classification |

`README_1.txt` records which columns of the early collection files came from which site.

## Matching

| File | Contents |
|---|---|
| `Control_Pool.csv` | Non-participating All-Stars and their plate appearances by half |
| `Statcast_Participants_H1.csv`, `Statcast_Pool_H1.csv` | First-half matching variables |
| `Matched_Pairs.csv` | The 71 matched pairs with their Mahalanobis distances |
| `Unmatched_Participants.csv` | The 14 participants without a match within the caliper |
| `Matching_Balance.csv`, `Matching_Reference_Stats.csv` | Standardized mean differences and standardization constants |

## Outcomes

| File | Contents |
|---|---|
| `Statcast_Batted_Balls.csv` | Every regular-season batted ball for the 156 analyzed player-seasons (66,364 rows) |
| `Statcast_HR_Participants.csv`, `Statcast_HR_Controls.csv` | Every home run with its spray angle and direction |
| `Analysis_Dataset.csv` | Rough-draft analysis dataset (FanGraphs outcomes, Pull-Air Index) |
| `Analysis_Dataset_Revised.csv` | Revised dataset: adds Pull-Air%, Pull%, Air%, Pull-GB%, Oppo%, and spray angle by half |
| `*_done.txt` | Progress logs for the Statcast download scripts (player-seasons already pulled) |

## Results

| File | Contents |
|---|---|
| `Revised_Results.csv` | Derby estimate, SE, *t*, *df*, *p*, CI, *R*², adjusted *R*², and *n* for every model |
| `Revised_Coefficients.csv` | Every coefficient of every model |
| `Revised_Robustness.csv`, `Revised_Diagnostics.csv` | Robust and clustered SEs, influence refits, assumption tests |
| `Revised_Group_Means.csv`, `Revised_Supporting.csv` | Group means by half; supporting *t*-tests |
| `Revised_PAI_Cancellation.csv` | How often the original index's components offset each other |
| `Additional_Checks.csv` | Smaller results cited in the paper and peer review response: pulled-ground-ball model, batting side, control overlap, home-run range, plate-appearance check |
| `WholeField_*.csv` | Whole-field analysis: dataset-average spray benchmark, Derby effect by group, interaction models, within-group changes |
| `Results.csv`, `Model_Diagnostics.csv`, `Model_Robustness.csv` | Rough-draft results (`Model_*` now reflect the revised models) |
