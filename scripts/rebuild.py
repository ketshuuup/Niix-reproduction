import csv, os, re, shutil, subprocess, sys, time, argparse

ap = argparse.ArgumentParser()
ap.add_argument("--limit", type=int, default=5)
ap.add_argument("--max-dl", type=float, default=300, help="Mo, saute au-delà")
ap.add_argument("--timeout", type=int, default=1200, help="secondes par étape")
ap.add_argument("--min-free", type=float, default=8, help="Go libres minimum")
ap.add_argument("--sample", default="~/tp4-nix/results/echantillon_1794205.csv")
ap.add_argument("--out", default="~/tp4-nix/results/rebuild_resultats.csv")
ap.add_argument("--gc-below", type=float, default=12, help="Go libres : lance le nettoyage")
a = ap.parse_args()

HOME = os.path.expanduser("~/tp4-nix")
REV = "8e3b64db39f2aaa14b35ee5376bd6a2e707cadc2"
URL = f"https://github.com/NixOS/nixpkgs/archive/{REV}.tar.gz"
os.makedirs(f"{HOME}/logs/rebuild", exist_ok=True)
OUT = os.path.expanduser(a.out)

def run(cmd, log, timeout):
    with open(log, "w") as f:
        try:
            p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
            return p.returncode
        except subprocess.TimeoutExpired:
            return "timeout"

def libre_go():
    return shutil.disk_usage("/").free / 2**30

faits = set()
if os.path.exists(OUT):
    faits = {r["attr"] for r in csv.DictReader(open(OUT))}
champs = ["attr", "strate", "statut_auteurs", "drv_identique", "dl_mo",
          "fetch", "check", "verdict", "duree_s", "libre_go"]
nouveau = not os.path.exists(OUT)
sortie = open(OUT, "a", newline="")
w = csv.DictWriter(sortie, fieldnames=champs)
if nouveau:
    w.writeheader()

lignes = [r for r in csv.DictReader(open(os.path.expanduser(a.sample)))
          if r["attr"] not in faits][:a.limit]

for r in lignes:
    if libre_go() < a.gc_below:
        subprocess.run(["nix-collect-garbage"], capture_output=True)
    if libre_go() < a.min_free:
        print(f"ARRÊT : seulement {libre_go():.1f} Go libres"); break
    attr = r["attr"].removesuffix(".x86_64-linux")
    t0 = time.time()
    res = dict(attr=r["attr"], strate=r["strate"], statut_auteurs=r["statut_auteurs"],
               drv_identique="", dl_mo="", fetch="", check="", verdict="")
    base = f"{HOME}/logs/rebuild/{attr}"

    inst = subprocess.run(["nix-instantiate", URL, "-A", attr],
                          capture_output=True, text=True, timeout=a.timeout)
    mon_drv = inst.stdout.strip().split("\n")[-1] if inst.returncode == 0 else ""
    res["drv_identique"] = (mon_drv.split("!")[0] == r["drv"])
    if not res["drv_identique"]:
        res["verdict"] = "drv_different" if mon_drv else "evaluation_echouee"
    else:
        dry = subprocess.run(["nix-build", URL, "-A", attr, "--dry-run"],
                             capture_output=True, text=True, timeout=a.timeout)
        txt = dry.stdout + dry.stderr
        m = re.search(r"([\d.]+) (KiB|MiB|GiB) download", txt)
        if m:
            v = float(m.group(1)); u = m.group(2)
            res["dl_mo"] = round(v / 1024 if u == "KiB" else v * 1024 if u == "GiB" else v, 1)
        if "will be built" in txt.split("will be fetched")[0]:
            res["verdict"] = "pas_dans_le_cache"
        elif res["dl_mo"] != "" and res["dl_mo"] > a.max_dl:
            res["verdict"] = "trop_lourd"
        else:
            res["fetch"] = run(["nix-build", URL, "-A", attr, "--no-out-link"], base + ".fetch.log", a.timeout)
            if res["fetch"] != 0:
                res["verdict"] = "fetch_echoue"
            else:
                res["check"] = run(["nix-build", URL, "-A", attr, "--no-out-link", "--check"], base + ".check.log", a.timeout)
                log = open(base + ".check.log", errors="replace").read()
                if res["check"] == 0:
                    res["verdict"] = "reproducible"
                elif res["check"] == "timeout":
                    res["verdict"] = "timeout"
                elif "may not be deterministic" in log or "differs from" in log:
                    res["verdict"] = "non_reproducible"
                else:
                    res["verdict"] = "autre_erreur"
    res["duree_s"] = round(time.time() - t0)
    res["libre_go"] = round(libre_go(), 1)
    w.writerow(res); sortie.flush()
    print(f"{r['attr']:55s} auteurs={r['statut_auteurs']:12s} moi={res['verdict']:18s} {res['duree_s']}s  libre={res['libre_go']}Go")
