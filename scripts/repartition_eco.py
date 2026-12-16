import json, os, re
import pandas as pd
pd.set_option("display.width", 200)
REV = "1794205"
base = os.path.expanduser("~/tp4-nix/does-functional-package-management-enable-reproducible-builds-at-scale")
R = os.path.expanduser("~/tp4-nix/results")

statut = {}
for l in open(f"{base}/analysis/cache/{REV}_res_cache.txt"):
    if l.strip():
        d = json.loads(l); statut[d["path"]] = d["status"]
pop = []
for l in open(f"{base}/data/eval_cache/{REV}/nix-eval-jobs-out.txt"):
    if l.strip():
        d = json.loads(l)
        if "error" not in d and "drvPath" in d:
            p = d["drvPath"]
            if p in statut and d["attr"].endswith(".x86_64-linux") and statut[p] in ("reproducible", "buildable"):
                pop.append(d["attr"])

def eco(a):
    e = a.split(".")[0] if a.count(".") >= 2 else "base"
    return re.sub(r"\d+", "", e)

a = pd.read_csv(f"{R}/rebuild_resultats.csv"); a = a[a.strate == "uniforme"]
b = pd.read_csv(f"{R}/rebuild_1200.csv")
ech = pd.concat([a, b]).drop_duplicates("attr").attr.tolist()
print("population :", len(pop), "| échantillon :", len(ech))

t = pd.DataFrame({
    "population %": pd.Series([eco(x) for x in pop]).value_counts(normalize=True) * 100,
    "échantillon %": pd.Series([eco(x) for x in ech]).value_counts(normalize=True) * 100,
}).fillna(0).round(2)
t["écart"] = (t["échantillon %"] - t["population %"]).round(2)
print(t.sort_values("population %", ascending=False).head(12))
