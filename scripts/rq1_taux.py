import json, glob, os
import pandas as pd

rows, ignorees = [], 0
for f in sorted(glob.glob("analysis/cache/*_res_cache.txt")):
    rev = os.path.basename(f).split("_")[0]
    with open(f) as fh:
        for ligne in fh:
            ligne = ligne.strip()
            if not ligne:
                continue
            try:
                d = json.loads(ligne)
            except json.JSONDecodeError:
                ignorees += 1
                continue
            rows.append((rev, d.get("status"), d.get("in_cache")))

df = pd.DataFrame(rows, columns=["rev", "status", "in_cache"])
print("Lignes lues :", len(df), "| lignes illisibles ignorées :", ignorees)
print("\nStatuts présents :")
print(df["status"].value_counts(dropna=False))

t = pd.crosstab(df["rev"], df["status"])
t["total"] = t.sum(axis=1)
if "reproducible" in t.columns:
    t["% reproductible"] = (100 * t["reproducible"] / t["total"]).round(2)
print("\nPar révision :")
print(t.to_string())
