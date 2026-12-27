import math
import matplotlib.pyplot as plt
import pandas as pd

CSV_FILE = "practice/game_adapt_results.csv"
SPEED = 5            
FPS = 60
OVERLAP = 50         
GOOD = 0.9           
FRAME_MS = 1000 / FPS

df = pd.read_csv(CSV_FILE)
print(f"读取 {CSV_FILE}：{len(df)} 行，{df['session_id'].nunique()} 局\n")
print("各种结果的次数:")
print(df["outcome"].value_counts().to_string(), "\n")

ok = df[df["outcome"] == "success"].copy()     

def frames_needed(delta):
    need_px = max(abs(delta) - (OVERLAP - 1), 0)
    return math.ceil(need_px / SPEED)

fx = ok["target_dx"].apply(frames_needed)
fy = ok["target_dy"].apply(frames_needed)

ok["calc_ideal_diag_ms"] = (pd.concat([fx, fy], axis=1).max(axis=1) - 1).clip(lower=0) * FRAME_MS
ok["calc_ideal_L_ms"] = (fx + fy - 1).clip(lower=0) * FRAME_MS

ok["calc_eff_diag"] = ok["calc_ideal_diag_ms"] / ok["movement_ms"]
ok["calc_eff_L"] = ok["calc_ideal_L_ms"] / ok["movement_ms"]

if "eff_L" in ok.columns:
    diff = (ok["calc_eff_L"] - ok["eff_L"]).abs().max()
    print(f"重新算的路线效率，和游戏里记录的，最大差 = {diff:.3f}（应该接近 0）\n")

summary = ok.groupby("session_id").agg(
    {"trial": "count", "reaction_ms": "median", "movement_ms": "median", "calc_eff_L": "median"}
)
summary.columns = ["成功次数", "反应中位数(ms)", "移动中位数(ms)", "路线效率中位数"]
summary["顺畅比例"] = ok.groupby("session_id")["calc_eff_L"].apply(lambda x: (x >= GOOD).mean())
print("每一局的概况:")
print(summary.round(2).to_string(), "\n")

if "level" in df.columns:
    adapt = df[df["phase"] == "adapt"]
    print("每一局，自适应阶段每次所在的距离档（1 近 · 2 中 · 3 远）:")
    for session, group in adapt.groupby("session_id"):
        print(f"  {session}: {group['level'].tolist()}")
    if "hint" in df.columns:
        print("\n出现过提示箭头的试次数:", int(df["hint"].sum()))
    print()

if "level" in ok.columns:
    adapt_ok = ok[ok["phase"] == "adapt"]
    for level, group in adapt_ok.groupby("level"):
        plt.scatter(group["trial"], group["calc_eff_L"], label=f"level {level}")
    plt.axhline(GOOD, color="gray", linestyle="--")
    plt.xlabel("Trial")
    plt.ylabel("Path efficiency")
    plt.legend()
    plt.savefig("efficiency_by_trial.png", dpi=150)
    plt.show()