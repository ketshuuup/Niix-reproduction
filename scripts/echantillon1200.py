import json, random, csv, os
from collections import Counter
REV = "1794205"
base = os.path.expanduser("~/tp4-nix/does-functional-package-management-enable-reproducible-builds-at-scale")
statut = {}
for l in open(f"{base}/analysis/cache/{REV}_res_cache.txt"):
    if l.strip():
        d = json.loads(l); statut[d["path"]] = d["status"]
jobs = []
for l in open(f"{base}/data/eval_cache/{REV}/nix-eval-jobs-out.txt"):
    if l.strip():
        d = json.loads(l)
        if "error" not in d and "drvPath" in d:
            jobs.append((d["attr"], d["drvPath"]))
joints = [(a, p, statut[p]) for a, p in jobs
          if p in statut and a.endswith(".x86_64-linux") and statut[p] in ("reproducible", "buildable")]
anciens = [r["attr"] for r in csv.DictReader(open(os.path.expanduser("~/tp4-nix/results/echantillon_1794205.csv")))
           if r["strate"] == "uniforme"]
deja = set(anciens)
pop = [j for j in joints if j[0] not in deja]
random.seed(2026)
nouveaux = random.sample(pop, 1200 - len(anciens))
with open(os.path.expanduser("~/tp4-nix/results/echantillon_1200.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["attr", "drv", "statut_auteurs", "strate"])
    for j in nouveaux: w.writerow([*j, "uniforme"])
print("population restante :", len(pop), "| nouveaux :", len(nouveaux), "| anciens déjà faits :", len(anciens))
print(Counter(j[2] for j in nouveaux))
