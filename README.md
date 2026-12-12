# Does the Home Run Derby Change How Hitters Hit?

DA 401 capstone (Denison University), Jack Rollo.

**Question.** How, if at all, does a Home Run Derby participant's batted-ball profile change from the first half to
the second half of the season, relative to a matched group of non-participating All-Stars?

**Design.** 85 eligible Derby participant-seasons (2015–2019, 2021–2026) are matched one-to-one with
non-participating All-Stars from the same season by Mahalanobis distance on six first-half Statcast variables
(71 matched pairs). The primary outcome is the first-to-second-half change in **Pull-Air%**, the share of batted
balls that were pulled line drives or fly balls, with its components **Pull%** and **Air%** reported separately.
Secondary outcomes are HR/FB and HR Pull%. An exploratory analysis asks whether participants with a whole-field approach (first-half Pull% below the
dataset average) change more than pull-oriented participants.

The full results, with every table and figure, are in [`code/revised_analysis.html`](code/revised_analysis.html).

## Repository layout

| Folder | Contents |
|---|---|
| `code/` | Every script, in the run order below, plus the knitted analysis (`revised_analysis.html`) |
| `data/` | Raw inputs, intermediate files, and results tables (see [`data/README.md`](data/README.md)) |
| `figures/` | Every figure in the paper; `figures/poster/` holds the poster charts |
| `writing/` | The final paper, its tracked-changes version, the peer review response, the defense slides, and earlier drafts (see [`writing/README.md`](writing/README.md)) |

## Setup

Clone the repository anywhere. Every script finds the repository root from its own location, so it can be run
from any working directory. In RStudio, open `da-401.Rproj`, which sets the working directory to the root.

**Python** (3.10 or later):

```
pip install -r requirements.txt
```

**R** (4.3 or later):

```r
install.packages(c("lmtest", "sandwich", "car", "ggplot2", "patchwork",
                   "knitr", "rmarkdown", "dplyr", "tidyr", "readr"))
```

Knitting the R Markdown files needs pandoc, which comes with RStudio.

## Reproducing the results

**Quick path.** The processed data are committed, so the analysis can be rerun without downloading anything:
open `code/revised_analysis.Rmd` in RStudio and click **Knit**, or run

```
Rscript -e "rmarkdown::render('code/revised_analysis.Rmd')"
```

This rewrites `code/revised_analysis.html`, the `data/Revised_*.csv`, `data/WholeField_*.csv`, and
`data/Additional_Checks.csv` tables, and figures `figR1`–`figR5`. `Additional_Checks.csv` holds the smaller
results cited in the paper and the peer review response (the pulled-ground-ball model, batting side of
unmatched participants, controls who were Derby participants in other seasons, the home-run range, and the
plate-appearance check).

**Full pipeline.** Steps 1, 3, 5, and 7 download from Baseball Savant or the MLB Stats API (step 7 takes about an
hour; the Statcast scripts skip player-seasons already pulled, so they can be stopped and restarted). FanGraphs
splits cannot be downloaded automatically; they were copied by hand into `data/fangraphs_exports/`.

| Step | Command | Output |
|---|---|---|
| 1 | `python code/build_control_pool.py` | `data/Control_Pool.csv` |
| 2 | `python code/pull_statcast_halves.py data/Control_Pool.csv 1st data/Statcast_Pool_H1.csv` (and the same for participants) | `data/Statcast_*_H1.csv` |
| 3 | `Rscript code/matching.R` | `data/Matched_Pairs.csv`, `data/Unmatched_Participants.csv`, `data/Matching_Balance.csv` |
| 4 | `python code/build_control_fangraphs.py` | `data/FanGraphs_Batted_Ball_Splits_Controls.csv` |
| 5 | `python code/hr_spray_statcast.py data/Participants_WithID.csv data/Statcast_HR_Participants.csv` (and controls) | `data/Statcast_HR_*.csv` |
| 6 | `python code/build_analysis_dataset.py` | `data/Analysis_Dataset.csv` |
| 7 | `python code/pull_batted_balls.py` | `data/Statcast_Batted_Balls.csv` |
| 8 | `python code/build_revised_outcomes.py` | `data/Analysis_Dataset_Revised.csv` |
| 9 | knit `code/revised_analysis.Rmd` | results tables, figures R1–R5, `code/revised_analysis.html` |
| 10 | `Rscript code/model_diagnostics.R` | `figures/figA1_diagnostics.png` (paper Figure B1) |
| 11 | `Rscript code/figures.R` | paper Figures 1, 2, and 4 |
| 12 | `Rscript code/poster_figures.R` | poster charts in `figures/poster/` |

`code/primary_analysis.R` is the rough draft's analysis with the original Pull-Air Index. It is kept so those
results can be reproduced; the revised analysis replaces it. `code/exploratory_analysis.Rmd` is the early
participants-only exploration.

## Figures in the paper

| Paper | File |
|---|---|
| Figure 1 | `figures/fig5_matching_distance.png` |
| Figure 2 | `figures/fig1_balance.png` |
| Figure 3 | `figures/figR2_pullair_by_half.png` |
| Figure 4 | `figures/fig4_hr_pull_by_half.png` |
| Figure 5 | `figures/figR3_effects.png` |
| Figure 6 | `figures/figR5_pull_change_vs_baseline.png` |
| Figure 7 | `figures/figR4_wholefield_effects.png` |
| Figure B1 | `figures/figA1_diagnostics.png` |
| Figure C1 | `figures/figR1_pai_cancellation.png` |

## Data sources

Baseball Savant (Statcast) via [pybaseball](https://github.com/jldbc/pybaseball), FanGraphs Splits Leaderboards,
the MLB Stats API, and the Chadwick Baseball Bureau register.
