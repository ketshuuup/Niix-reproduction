import pandas as pd, os, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = os.path.expanduser("~/tp4-nix/results")
a = pd.read_csv(f"{R}/rebuild_resultats.csv"); a = a[a.strate == "uniforme"]
b = pd.read_csv(f"{R}/rebuild_1200.csv")
d = pd.concat([a, b]).drop_duplicates("attr", keep="last")
c = d[d.verdict.isin(["reproducible", "non_reproducible"])].copy()

def eco(x):
    e = x.split(".")[0] if x.count(".") >= 2 else "base"
    return re.sub(r"\d+", "", e)
c["eco"] = c.attr.map(eco)
g = c.groupby("eco").agg(n=("attr", "size"), nr=("verdict", lambda s: int((s == "non_reproducible").sum())))
g = g[g.n >= 20]
g["pct"] = 100 * g.nr / g.n
g = g.sort_values("pct")

fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
ax[0].barh(g.index, g.pct, color="#c0504d")
for i, (p, n) in enumerate(zip(g.pct, g.n)):
    ax[0].text(p + 0.8, i, f"{p:.1f} % (n={n})", va="center", fontsize=8)
ax[0].set_xlabel("% non reproductibles (paquets comparables)")
ax[0].set_xlim(0, 70)
ax[0].set_title("Par écosystème (écosystèmes avec n ≥ 20)")

v = d.verdict.value_counts()
ax[1].bar(v.index, v.values, color="#4f81bd")
ax[1].set_title(f"Verdicts de nos rebuilds (n={len(d)})")
ax[1].tick_params(axis="x", rotation=40)
for i, x in enumerate(v.values):
    ax[1].text(i, x + 10, str(x), ha="center", fontsize=8)
plt.tight_layout()
plt.savefig(f"{R}/nos_resultats.png", dpi=150)
print(g)
print(v)
