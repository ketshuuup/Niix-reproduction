import pandas as pd, math, os
pd.set_option("display.width", 220); pd.set_option("display.max_columns", None)
R = os.path.expanduser("~/tp4-nix/results")

a = pd.read_csv(f"{R}/rebuild_resultats.csv")
b = pd.read_csv(f"{R}/rebuild_1200.csv")
d = pd.concat([a, b], ignore_index=True).drop_duplicates("attr", keep="last")
print("lignes fusionnées :", len(d), "| strates :", d.strate.value_counts().to_dict())
d = d[d.strate == "uniforme"]
print("paquets de l'échantillon aléatoire traités :", len(d), "sur 1200")

def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k / n
    c = (p + z*z/(2*n)) / (1 + z*z/n)
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return c - h, c + h

print("\n=== Verdicts ===")
print(pd.crosstab(d.statut_auteurs, d.verdict, margins=True))

ok = ["reproducible", "non_reproducible"]
comp = d[d.verdict.isin(ok)].copy()
print(f"\nPaquets comparables : {len(comp)} ({100*len(comp)/len(d):.1f} %)")
print("Non comparables :", d[~d.verdict.isin(ok)].verdict.value_counts().to_dict())

comp["accord"] = ((comp.statut_auteurs == "reproducible") & (comp.verdict == "reproducible")) | \
                 ((comp.statut_auteurs == "buildable") & (comp.verdict == "non_reproducible"))
n = len(comp)
for nom, k in [("Accord avec les auteurs", int(comp.accord.sum())),
               ("Non reproductibles chez nous", int((comp.verdict == "non_reproducible").sum())),
               ("Non reproductibles chez les auteurs (mêmes paquets)", int((comp.statut_auteurs == "buildable").sum()))]:
    lo, hi = wilson(k, n)
    print(f"{nom} : {k}/{n} = {100*k/n:.2f} %  (IC95 Wilson : {100*lo:.1f} à {100*hi:.1f} %)")
print("Référence : 11,98 % de buildable dans la population (6 764 / 56 463)")

print("\n=== Désaccords ===")
des = comp[~comp.accord]
print(des[["attr", "statut_auteurs", "verdict", "duree_s"]].to_string() if len(des) else "aucun")

print("\n=== Par écosystème (paquets comparables) ===")
comp["eco"] = comp.attr.where(comp.attr.str.count(r"\.") >= 2).str.split(".").str[0].fillna("base")
comp["eco"] = comp.eco.str.replace(r"\d+", "", regex=True)
g = comp.groupby("eco").agg(n=("attr", "size"), non_repro=("verdict", lambda s: int((s == "non_reproducible").sum())))
g["% non repro"] = (100 * g.non_repro / g.n).round(1)
print(g.sort_values("n", ascending=False).head(8))
