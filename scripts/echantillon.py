import json, random, csv, os
from collections import Counter

REV = "1794205"
base = os.path.expanduser("~/tp4-nix/does-functional-package-management-enable-reproducible-builds-at-scale")

statut = {}
with open(f"{base}/analysis/cache/{REV}_res_cache.txt") as f:
    for l in f:
        if l.strip():
            d = json.loads(l)
            statut[d["path"]] = d["status"]

jobs = []
with open(f"{base}/data/eval_cache/{REV}/nix-eval-jobs-out.txt") as f:
    for l in f:
        if l.strip():
            d = json.loads(l)
            if "error" not in d and "drvPath" in d:
                jobs.append((d["attr"], d["drvPath"]))

print("exemples d'attributs :", [a for a, _ in random.Random(1).sample(jobs, 8)])
print("suffixes :", Counter(a.split(".")[-1] for a, _ in jobs).most_common(5))

joints = [(a, p, statut[p]) for a, p in jobs if p in statut and a.endswith(".x86_64-linux")]
print("jobs x86_64-linux avec statut :", len(joints))
repro = [j for j in joints if j[2] == "reproducible"]
build = [j for j in joints if j[2] == "buildable"]
print("reproducibles :", len(repro), "| buildable :", len(build))

random.seed(42)
uniforme = random.sample([j for j in joints if j[2] in ("reproducible", "buildable")], 30)
deja = {j[0] for j in uniforme}
cibles = random.sample([j for j in build if j[0] not in deja], 10)

out = os.path.expanduser("~/tp4-nix/results/echantillon_1794205.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["attr", "drv", "statut_auteurs", "strate"])
    for j in uniforme: w.writerow([*j, "uniforme"])
    for j in cibles: w.writerow([*j, "buildable"])
print("\nÉchantillon enregistré :", out)
for j in uniforme + cibles:
    print(f"  {j[0]:55s} {j[2]}")
