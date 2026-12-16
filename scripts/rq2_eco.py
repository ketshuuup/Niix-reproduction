import json, glob, os, re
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
                eco = d.get("ecosystem")
                if eco:
                    eco = re.sub(r"\d+", "", eco)   # python310Packages -> pythonPackages
                rows.append((rev, d.get("status"), eco))
df = pd.DataFrame(rows, columns=["rev", "status", "eco"]).dropna(subset=["eco"])
df = df[df["status"].isin(["reproducible", "buildable", "failed"])]

cibles = {"pythonPackages": "Python", "haskellPackages": "Haskell",
          "perlPackages": "Perl", "base": "base"}
plt.figure(figsize=(10, 4.5))
for eco, label in cibles.items():
    sub = df[df["eco"] == eco]
    t = pd.crosstab(sub["rev"], sub["status"])
    taux = (100 * t["reproducible"] / t.sum(axis=1)).reindex(sorted(df["rev"].unique()))
    print(label, "révisions sans données :", list(taux[taux.isna()].index))
    print(label, "min", round(taux.min(), 2), "max", round(taux.max(), 2), "dernier", round(taux.dropna().iloc[-1], 2))
    plt.plot(range(len(taux)), taux.values, marker="o", label=label)
revs = sorted(df["rev"].unique())
plt.xticks(range(len(revs)), revs, rotation=60, fontsize=7)
plt.ylabel("% reproductible"); plt.legend(); plt.grid(alpha=0.3)
plt.title("Reproductibilité par écosystème (RQ2)")
plt.tight_layout()
plt.savefig(os.path.expanduser("~/tp4-nix/results/rq2_ecosystemes.png"), dpi=150)
