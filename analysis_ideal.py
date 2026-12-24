import math
import pandas as pd

SPEED = 5             
FRAME_MS = 1000 / 60   
OVERLAP = 50           

df = pd.read_csv("practice/game_results_v4.csv")
ok = df[df["outcome"] == "success"].copy()

ok["check"] = (ok["target_dx"] ** 2 + ok["target_dy"] ** 2) ** 0.5 - ok["distance_px"]
print("最大误差(px):", ok["check"].abs().max().round(2))

def frames_needed(delta):
    need_px = max(abs(delta) - (OVERLAP - 1), 0)
    return math.ceil(need_px / SPEED)

fx = ok["target_dx"].apply(frames_needed)
fy = ok["target_dy"].apply(frames_needed)

ok["ideal_diag_ms"] = (pd.concat([fx, fy], axis=1).max(axis=1) - 1).clip(lower=0) * FRAME_MS
ok["ideal_L_ms"] = (fx + fy - 1).clip(lower=0) * FRAME_MS

ok["eff_diag"] = ok["ideal_diag_ms"] / ok["movement_ms"]
ok["eff_L"] = ok["ideal_L_ms"] / ok["movement_ms"]

cols = ["phase", "trial", "target_dx", "target_dy", "movement_ms",
        "ideal_diag_ms", "ideal_L_ms", "eff_diag", "eff_L"]
print(ok[cols].round(2).to_string(index=False))

print(ok.groupby("session_id")[["reaction_ms", "movement_ms", "total_ms"]].median().round(0))
print(ok.groupby("session_id")["eff_L"].median().round(2))