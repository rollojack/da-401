"""
Pull every regular-season batted ball for each analysed player-season.

Used for the revised outcome measures (pulled-air rate, air rate, spray
distribution), which need ball-level direction AND trajectory together - the
original Pull-Air Index averaged two separate FanGraphs rates and could not
tell a pulled fly ball from a pulled grounder plus an opposite-field fly ball.

Player-seasons pulled: all 85 eligible Derby participants (matched or not)
and all 71 matched controls, read from data/Matched_Pairs.csv and
data/Unmatched_Participants.csv.

One Statcast request per player-season (full calendar year); each batted ball
is assigned to a half with savant_pull.py's All-Star Game dates and saved with
its trajectory and hit coordinates, so every metric can be recomputed later
without re-pulling. Re-running skips player-seasons already in the output.

Output: data/Statcast_Batted_Balls.csv (one row per batted ball)

Usage (from anywhere):
    python code/pull_batted_balls.py
"""
import importlib.util
import os
import sys

import pandas as pd
from pybaseball import statcast_batter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "Statcast_Batted_Balls.csv")
DONE = os.path.join(DATA, "Statcast_Batted_Balls_done.txt")

_spec = importlib.util.spec_from_file_location("savant_pull", os.path.join(DATA, "savant_pull.py"))
savant_pull = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(savant_pull)

KEEP = ["game_date", "game_pk", "at_bat_number", "stand", "events", "bb_type",
        "launch_speed", "launch_angle", "hc_x", "hc_y",
        "bat_speed", "swing_length", "attack_angle"]
COLUMNS = ["Player", "MLBAM ID", "Season", "Half"] + KEEP


def todo_list():
    pairs = pd.read_csv(os.path.join(DATA, "Matched_Pairs.csv"))
    un = pd.read_csv(os.path.join(DATA, "Unmatched_Participants.csv"))
    rows = pd.concat([
        pairs[["participant", "participant_id", "season"]].set_axis(["Player", "MLBAM ID", "Season"], axis=1),
        un[["player", "mlbam_id", "season"]].set_axis(["Player", "MLBAM ID", "Season"], axis=1),
        pairs[["control", "control_id", "season"]].set_axis(["Player", "MLBAM ID", "Season"], axis=1),
    ])
    return rows.drop_duplicates(["MLBAM ID", "Season"])


def pull_season(player, mlbam_id, season):
    asg = savant_pull.ALL_STAR_GAME_DATE[int(season)]
    df = statcast_batter(f"{season}-01-01", f"{season}-12-31", int(mlbam_id))
    df = df[(df["game_type"] == "R") & (df["type"] == "X")].copy()   # balls in play
    for c in KEEP:
        if c not in df.columns:
            df[c] = pd.NA
    df["Half"] = ["1st" if d <= asg else "2nd" for d in pd.to_datetime(df["game_date"]).dt.date]
    df["Player"], df["MLBAM ID"], df["Season"] = player, mlbam_id, season
    # statcast_batter occasionally returns duplicate pitches
    return df[COLUMNS].drop_duplicates(["game_pk", "at_bat_number"])


def main():
    global OUT, DONE
    # Optional "--reverse": work from the end of the list into a second file so
    # two copies can run at once; build_revised_outcomes.py reads both.
    reverse = "--reverse" in sys.argv
    if reverse:
        OUT = OUT.replace(".csv", "_part2.csv")
    todo = todo_list()
    done = set()
    for p in {DONE, DONE.replace("_done", "_part2_done")}:
        if os.path.exists(p):
            done |= {tuple(map(int, l.split(","))) for l in open(p) if l.strip()}
    DONE = OUT.replace(".csv", "_done.txt")
    if not os.path.exists(OUT):
        pd.DataFrame(columns=COLUMNS).to_csv(OUT, index=False)
    todo = [r for r in todo.itertuples(index=False) if (int(r[1]), int(r[2])) not in done]
    if reverse:
        todo = todo[::-1]
    print(f"{len(todo)} player-seasons to pull ({len(done)} already done)", flush=True)
    for i, (player, pid, season) in enumerate(todo, 1):
        try:
            bb = pull_season(player, pid, season)
        except Exception as e:
            print(f"[{i}/{len(todo)}] {player} {season}: ERROR {e}", flush=True)
            continue
        bb.to_csv(OUT, mode="a", header=False, index=False)
        with open(DONE, "a") as f:
            f.write(f"{int(pid)},{int(season)}\n")
        print(f"[{i}/{len(todo)}] {player} {season}: {len(bb)} BIP", flush=True)


if __name__ == "__main__":
    main()
