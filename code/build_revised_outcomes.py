"""
Revised outcome measures (replaces the Pull-Air Index as the primary outcome).

Peer review pointed out that the Pull-Air Index, PAI = (zPull + zFB) / 2,
lets its two components cancel: a hitter whose Pull% rises while his FB% falls
can show no change in PAI, and a hitter who pulls more grounders and lifts
more balls the other way can show a rise. This script measures direction and
trajectory on the SAME batted ball instead, from Statcast, and keeps the
components separate:

    Pull-Air%   pulled line drives + fly balls / batted balls   (primary)
    Pull%       pulled batted balls / batted balls               (component)
    Air%        line drives + fly balls / batted balls           (component)
    Pull-GB%    pulled ground balls / batted balls               (descriptive: "rolling over")
    Air|Pull    share of pulled balls that were in the air        (descriptive)
    Oppo%, Cent%, mean spray angle                                (full-field analysis)

Direction uses the validated home-run classification (code/hr_spray_statcast.py):
spray angle from hit coordinates, flipped by the batter's side on that pitch,
pull > +15 degrees, opposite field < -15 degrees, centre otherwise. Batted-ball
type is Statcast's launch-angle-based bb_type; "air" = line_drive + fly_ball
(pop-ups are excluded because they are almost never productive).
All rates use batted balls with recorded coordinates as the denominator.

Everything is in raw percentage points - no standardisation - so each estimate
reads directly as "percentage points of batted balls".

Input:  data/Statcast_Batted_Balls.csv (code/pull_batted_balls.py),
        data/Analysis_Dataset.csv      (code/build_analysis_dataset.py)
Output: data/Analysis_Dataset_Revised.csv

Usage (from anywhere):
    python code/build_revised_outcomes.py
"""
import math
import os

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATA = os.path.join(ROOT, "data")
THRESHOLD = 15


def spray_angle(bb):
    angle = np.degrees(np.arctan2(bb["hc_x"] - 125.42, 198.27 - bb["hc_y"]))
    # Negative angle = toward left field, which is a right-handed batter's pull side.
    return np.where(bb["stand"] == "L", angle, -angle)


def half_metrics(g):
    g = g.dropna(subset=["hc_x", "hc_y"])
    n = len(g)
    if n == 0:
        return pd.Series(dtype=float)
    pull = g.pull_angle > THRESHOLD
    oppo = g.pull_angle < -THRESHOLD
    air = g.bb_type.isin(["line_drive", "fly_ball"])
    gb = g.bb_type == "ground_ball"
    pct = lambda mask: 100 * mask.sum() / n
    return pd.Series({
        "BIP": n,
        "PullAir%": pct(pull & air),
        "Pull%": pct(pull),
        "Air%": pct(air),
        "PullGB%": pct(pull & gb),
        "AirGivenPull%": 100 * (pull & air).sum() / pull.sum() if pull.sum() else np.nan,
        "Oppo%": pct(oppo),
        "Cent%": pct(~pull & ~oppo),
        "SprayAngle": g.pull_angle.mean(),
    })


def main():
    parts = [os.path.join(DATA, f) for f in ("Statcast_Batted_Balls.csv", "Statcast_Batted_Balls_part2.csv")]
    bb = pd.concat([pd.read_csv(p) for p in parts if os.path.exists(p)])
    bb = bb.drop_duplicates(["MLBAM ID", "Season", "game_pk", "at_bat_number"])
    bb["pull_angle"] = spray_angle(bb)
    print(f"{len(bb):,} batted balls; {bb.hc_x.isna().mean():.1%} without coordinates")

    met = (bb.groupby(["MLBAM ID", "Season", "Half"]).apply(half_metrics, include_groups=False)
             .unstack("Half"))
    met.columns = [f"{v}_{h}" for v, h in met.columns]
    met = met.reset_index().rename(columns={"MLBAM ID": "mlbam_id", "Season": "season"})
    for v in ["PullAir%", "Pull%", "Air%", "PullGB%", "AirGivenPull%", "Oppo%", "Cent%", "SprayAngle"]:
        met[f"{v}_change"] = met[f"{v}_2nd"] - met[f"{v}_1st"]

    d = pd.read_csv(os.path.join(DATA, "Analysis_Dataset.csv"))
    d = d.merge(met, on=["mlbam_id", "season"], how="left", suffixes=("", "_sc"))
    # FanGraphs versions (the original outcome source) kept under fg_ names
    d = d.rename(columns={"Pull%_1st": "fg_pull_1st", "Pull%_2nd": "fg_pull_2nd",
                          "FB%_1st": "fg_fb_1st", "FB%_2nd": "fg_fb_2nd"})
    for c in list(d.columns):
        if c.endswith("_sc"):
            d = d.rename(columns={c: c[:-3]})
    d["fg_pull_change"] = d.fg_pull_2nd - d.fg_pull_1st
    d["fg_fb_change"] = d.fg_fb_2nd - d.fg_fb_1st

    out = os.path.join(DATA, "Analysis_Dataset_Revised.csv")
    d.to_csv(out, index=False)
    print(f"Wrote {len(d)} rows to {out}; missing Pull-Air%: {d['PullAir%_change'].isna().sum()}")
    print(d.groupby("group")[["PullAir%_1st", "PullAir%_2nd", "Pull%_1st", "Air%_1st", "BIP_1st", "BIP_2nd"]]
          .mean().round(1))


if __name__ == "__main__":
    main()
