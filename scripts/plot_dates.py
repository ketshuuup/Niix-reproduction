import json, glob, os, re
from datetime import datetime, timezone
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

dates = {}
for l in open("analysis/evals-sorted"):
    p = l.split()
    if len(p) >= 3:
        dates[p[0]] = datetime.fromtimestamp(int(p[2]), tz=timezone.utc)

rows = []
for f in sorted(glob.glob("analysis/cache/*_res_cache.txt")):
    rev = os.path.basename(f).split("_")[0]
    with open(f) as fh:
        for l in fh:
            if l.strip():
                d = json.loads(l)
                eco = d.get("ecosystem")
                rows.append((rev, d.get("status"), re.sub(r"\d+", "", eco) if eco else None))
df = pd.DataFrame(rows, columns=["rev", "status", "eco"])
df = df[df["status"].isin(["reproducible", "buildable", "failed"])]
df["date"] = df["rev"].map(dates)

def taux(sub):
    t = pd.crosstab(sub["date"], sub["status"])
    return 100 * t["reproducible"] / t.sum(axis=1)

out = os.path.expanduser("~/tp4-nix/results")
g = taux(df)
g.to_csv(f"{out}/taux_par_date.csv", header=["pct_reproductible"])

plt.figure(figsize=(10, 4.5))
plt.plot(g.index, g.values, marker="o")
plt.axvline(datetime(2020, 6, 14, tzinfo=timezone.utc), color="red", ls="--", alpha=.5)
plt.text(datetime(2020, 7, 1, tzinfo=timezone.utc), g.min(), "juin 2020 (pip)", color="red", fontsize=8)
plt.ylabel("% reproductible"); plt.grid(alpha=.3)
plt.title("Reproductibilité des paquets nixpkgs au fil du temps (données des auteurs)")
plt.tight_layout(); plt.savefig(f"{out}/rq1_dates.png", dpi=150)

plt.figure(figsize=(10, 4.5))
for eco, label in {"pythonPackages": "Python", "haskellPackages": "Haskell", "perlPackages": "Perl", "base": "base"}.items():
    s = taux(df[df["eco"] == eco])
    plt.plot(s.index, s.values, marker="o", label=label)
plt.ylabel("% reproductible"); plt.legend(); plt.grid(alpha=.3)
plt.title("Par écosystème au fil du temps (données des auteurs)")
plt.tight_layout(); plt.savefig(f"{out}/rq2_dates.png", dpi=150)
print("dates :", sorted(d.strftime("%Y-%m-%d") for d in set(dates.values())))
