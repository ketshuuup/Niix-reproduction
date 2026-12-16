import json, glob, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

rows = []
for f in sorted(glob.glob("analysis/cache/*_res_cache.txt")):
    rev = os.path.basename(f).split("_")[0]
    with open(f) as fh:
        for ligne in fh:
            if ligne.strip():
                d = json.loads(ligne)
                rows.append((rev, d.get("status"), d.get("ecosystem")))
df = pd.DataFrame(rows, columns=["rev", "status", "ecosystem"])

t = pd.crosstab(df["rev"], df["status"])
taux = 100 * t["reproducible"] / (t["reproducible"] + t["buildable"])
taux.to_csv(os.path.expanduser("~/tp4-nix/results/rq1_taux.csv"), header=["pct_reproductible"])

plt.figure(figsize=(10, 4))
plt.plot(range(len(taux)), taux.values, marker="o")
plt.xticks(range(len(taux)), taux.index, rotation=60, fontsize=7)
plt.ylabel("% reproductible")
plt.title("Taux de reproductibilité par révision (reproductible / (repro + buildable))")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.expanduser("~/tp4-nix/results/rq1_evolution.png"), dpi=150)

# RQ2 : top écosystèmes (dernière révision)
last = df[df["rev"] == df["rev"].max()].dropna(subset=["ecosystem"])
eco = pd.crosstab(last["ecosystem"], last["status"])
eco["total"] = eco.sum(axis=1)
eco["% repro"] = (100 * eco["reproducible"] / (eco["reproducible"] + eco["buildable"])).round(1)
print(eco.sort_values("total", ascending=False).head(10)[["reproducible", "buildable", "total", "% repro"]])
