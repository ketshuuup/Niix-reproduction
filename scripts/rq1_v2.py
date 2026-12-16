import json, glob, os
import pandas as pd

rows = []
for f in sorted(glob.glob("analysis/cache/*_res_cache.txt")):
    rev = os.path.basename(f).split("_")[0]
    with open(f) as fh:
        for ligne in fh:
            if ligne.strip():
                rows.append((rev, json.loads(ligne).get("status")))
df = pd.DataFrame(rows, columns=["rev", "status"])
t = pd.crosstab(df["rev"], df["status"])
t["total"] = t.sum(axis=1)

r = pd.DataFrame(index=t.index)
r["A repro/total"] = 100 * t["reproducible"] / t["total"]
r["B repro/(repro+buildable)"] = 100 * t["reproducible"] / (t["reproducible"] + t["buildable"])
r["C 1-failed/total"] = 100 * (1 - t["failed"] / t["total"])
print(r.round(2).to_string())
print("\nB : min =", r["B repro/(repro+buildable)"].min().round(2),
      "max =", r["B repro/(repro+buildable)"].max().round(2))
print("C : min =", r["C 1-failed/total"].min().round(2),
      "max =", r["C 1-failed/total"].max().round(2))
