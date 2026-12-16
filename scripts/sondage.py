import csv, filecmp, json, os, random, re, shutil, subprocess, sys, time
import pandas as pd

HOME = os.path.expanduser("~/tp4-nix"); R = f"{HOME}/results"
URL = "https://github.com/NixOS/nixpkgs/archive/8e3b64db39f2aaa14b35ee5376bd6a2e707cadc2.tar.gz"
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 40
os.makedirs(f"{HOME}/logs/sondage", exist_ok=True)

a = pd.read_csv(f"{R}/rebuild_resultats.csv"); a = a[a.strate == "uniforme"]
b = pd.read_csv(f"{R}/rebuild_1200.csv")
d = pd.concat([a, b]).drop_duplicates("attr", keep="last")
pop = sorted(d[d.verdict == "non_reproducible"].attr)
sample = random.Random(2027).sample(pop, 40)
pd.DataFrame({"attr": sample}).to_csv(f"{R}/sondage_echantillon.csv", index=False)
print(len(pop), "non reproductibles ; échantillon :", len(sample), flush=True)

OUT = f"{R}/sondage_resultats.csv"
done = set(pd.read_csv(OUT).attr) if os.path.exists(OUT) else set()
todo = [x for x in sample if x not in done][:LIMIT]

HASH = re.compile(rb"[0-9a-df-np-sv-z]{32}")
def strs(path):
    with open(path, "rb") as f: data = f.read(200_000_000)
    return {HASH.sub(b"", s) for s in re.findall(rb"[\x20-\x7e]{6,}", data)}

def compare(ref, chk):
    files = set()
    for base in (ref, chk):
        for root, _, fs in os.walk(base):
            for f in fs: files.add(os.path.relpath(os.path.join(root, f), base))
    res = []
    for rel in sorted(files):
        p1, p2 = os.path.join(ref, rel), os.path.join(chk, rel)
        if not (os.path.lexists(p1) and os.path.lexists(p2)):
            res.append((rel, "absent", [])); continue
        if os.path.islink(p1) or os.path.islink(p2):
            if os.path.islink(p1) and os.path.islink(p2) and os.readlink(p1) == os.readlink(p2): continue
            res.append((rel, "lien", [])); continue
        if filecmp.cmp(p1, p2, shallow=False): continue
        ours = [s for s in (strs(p2) - strs(p1)) if b"2026" in s]
        res.append((rel, "contenu", [s[:120].decode("ascii", "replace") for s in ours[:3]]))
    return res

new = not os.path.exists(OUT)
fh = open(OUT, "a", newline=""); w = csv.writer(fh)
if new: w.writerow(["attr", "code", "nb_fichiers_diff", "date2026", "fichiers", "exemples"])

for attr_full in todo:
    if shutil.disk_usage("/").free / 2**30 < 6:
        print("ARRÊT : moins de 6 Go libres"); break
    attr = attr_full.removesuffix(".x86_64-linux"); t0 = time.time()
    log = f"{HOME}/logs/sondage/{attr}.log"
    try:
        with open(log, "w") as f:
            code = subprocess.run(["nix-build", URL, "-A", attr, "--no-out-link", "--check", "-K"],
                                  stdout=f, stderr=subprocess.STDOUT, timeout=900).returncode
    except subprocess.TimeoutExpired:
        code = "timeout"
    text = open(log, errors="replace").read()
    outs = sorted(set(re.findall(r'output "(/nix/store/[^"]+)" differs', text)))
    diffs = []
    for o in outs:
        if os.path.isdir(o + ".check"): diffs += compare(o, o + ".check")
    hit = any(ex for _, k, ex in diffs if k == "contenu")
    ex = " || ".join(e for _, _, exs in diffs for e in exs)[:400]
    w.writerow([attr_full, code, len(diffs), hit, ";".join(r for r, _, _ in diffs[:3]), ex]); fh.flush()
    print(f"{attr_full:55s} code={code} fichiers_diff={len(diffs)} 2026={hit} {round(time.time()-t0)}s", flush=True)
