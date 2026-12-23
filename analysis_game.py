import pandas as pd

df = pd.read_csv("practice/game_results_v2.csv")
print(df.head())
print(df["outcome"].value_counts())

ok = df[df["outcome"] == "success"]
print(ok[["reaction_ms", "movement_ms", "total_ms"]].describe())

import numpy as np
import matplotlib.pyplot as plt

print(ok[["distance_px", "reaction_ms", "movement_ms", "total_ms"]].corr().round(2))

slope, intercept = np.polyfit(ok["distance_px"], ok["movement_ms"], 1)
print(f"每多 100 像素，移动时间约多 {slope * 100:.0f} 毫秒")

for phase, group in ok.groupby("phase"):
    plt.scatter(group["distance_px"], group["movement_ms"], label=phase)
xs = np.array([ok["distance_px"].min(), ok["distance_px"].max()])
plt.plot(xs, intercept + slope * xs, color="gray")
plt.xlabel("Distance to target (px)")
plt.ylabel("Movement time (ms)")
plt.legend()
plt.savefig("distance_vs_movement.png", dpi=150)
plt.show()

ok = ok.copy()
ok["expected_ms"] = intercept + slope * ok["distance_px"]
ok["residual_ms"] = ok["movement_ms"] - ok["expected_ms"]
print(ok.groupby("phase")["residual_ms"].agg(["median", "std", "count"]).round(0))