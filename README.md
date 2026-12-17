# Reproduction de « Does Functional Package Management Enable Reproducible Builds at Scale? Yes » (MSR 2025)

TP4 Reproductibilité · INSA 2627 · décembre 2026

## Introduction

Le papier de Malka, Zacchiroli et Zimmermann reconstruit 709 816 builds de nixpkgs (17 révisions, 2017–2023) et compare chacun au binaire officiel de `cache.nixos.org`. Il annonce 69 à 91 % de builds reproductibles bit à bit.

Notre travail : **(A)** refaire leurs calculs sur leurs données publiée **(B)** reconstruire nous-mêmes 1 200 paquets tirés au hasard à la révision d'avril 2023. Résultat : 1 152 des 1 154 paquets comparables donnent le même verdict que les auteurs (99,83 %), deux divergent (`nvc`, `virtio_vmmci`) sans cause identifiée, 46 paquets ne sont pas comparables.

### What the study is about

- **Question.** Nix permet-il des builds reproductibles bit à bit à grande échelle ?
- **Lacune.** Les travaux précédents s'appuient sur le suivi de Debian ou sur des entretiens ; ici, on reconstruit réellement et on conserve les différences (diffoscopes).
- **Résultats du papier.** Rebuildability 99,68–99,95 %, reproductibilité 69–91 % (régression en juin 2020), 14,8 % des échecs dus à des dates embarquées.

## What reproducing requires

- **Données et code.** Le dépôt des auteurs est public (commit `93663673a99ac5df6d4a964665a542404a06ae26`) avec un aperçu des données : `analysis/cache` .
- **Ressources.** Auteurs : 19 machines, 14 296 heures de build. Nous : un portable Ubuntu 24.04, 2,1 Go de disque libre au départ (libérés jusqu'à 20–37 Go). Réalisable : la partie A et le rebuild de 1 200 paquets à une révision.

## Ambiguities and variability factors

- Le taux de reproductibilité n'est pas défini dans le texte. Le notebook utilise reproducible / (reproducible + buildable + failed), et le « 69 % » est la **deuxième** plus petite valeur deplus le creux de 2020 peut etre ignoré.
- Le traitement de `invalid_outputs` et `other_error` n'est pas expliqué chez eux et chez nous
- **Facteurs de variation :** version de Nix (2.18/2.19 contre 2.35), matériel, système, année de build (2024 contre 2026), cache binaire, un seul `--check` par paquet.

## Reproducibility

### Requirements

- Docker. Image : Python 3.14, pandas 3.0.4, matplotlib 3.11.2, numpy 2.5.5, git.
- Pendant le travail : Ubuntu 24.04, Nix 2.35.2, Python 3.14.7. 
- **Choix faute de précision :** révision 1794205 (commit nixpkgs `8e3b64db39f2aaa14b35ee5376bd6a2e707cadc2`), temps limite de 20 minutes par étape, seuil de 300 Mo, graines 42, 2026 et 2027.

### Setting up the environment

```bash
docker build -t reproducible-project .
docker run -it reproducible-project
```


### Reproducing the results

```bash
docker run --name repro reproducible-project        # lance bash scripts/run_analysis.sh
docker cp repro:/root/tp4-nix/results ./results_docker
```

`scripts/run_analysis.sh` (fourni) rejoue les calculs de la partie A, vérifie que le tirage est identique, puis relance l'analyse et compare les sorties à celles du dépôt.

Rebuild :

```bash
python3 -u scripts/rebuild.py --sample results/echantillon_1200.csv --out results/rebuild_1200.csv --limit 100000
```

Le script amelioree par ia reprend où il s'est arrêté ; compter plusieurs heures.


## Reproduced results

| Résultat | Papier | Nous | Commentaire |
|---|---|---|---|
| Nombre de builds | 709 816 | 709 816 | Identique. |
| Rebuildability (Fig. 6) | 99,68–99,95 % | 99,68–99,95 % | Identique. |
| Reproductibilité (Fig. 7) | 69–91 % | 68,87–90,82 % | Concordant (hors creux de 2020). |
| Régression de juin 2020 | oui | 62,50 % | Retrouvée. |
| Python, creux 2020 | 6,01 % | environ 6,7 % | Proche. |
| Python, déc. 2017 | 27,64 % | environ 36 % | **Écart** (déduplication ? non testé). |
| Haskell | environ 60 %, −7 points | environ 59 % à 51 % | Cohérent. |
| Dates embarquées | 14,8 % | 1 cas sur 40 | Non comparable (sondage de 40 paquets). |

**Partie B** (1 200 paquets, avril 2023) : 1 154 comparables, accord **99,83 %**, 
Non reproductibles : 10,05 % chez nous plus de detaille regardez le rapport

### Deviations and challenges

- **`nvc`** : reproductible chez les auteurs, non chez nous, de façon déterministe ; ni le nombre de cœurs ni le mode d'évaluation n'expliquent l'écart. **`virtio_vmmci`** : intermittent. Causes inconnues.
- **19 paquets** buildable chez les auteurs pour lesquels notre Nix calcule une autre dérivation,ona  donc decider d eles mettre dans la categorie non comparables.
- **Réseau** : trois faux verdicts dus à des coupures.
- **date** (40 de nos non-reproductibles) : une date de build embarquée trouvée (`OpenOfficeOODoc` : 2023-04-18 chez eux et 2026-12-14 chez nous). Les autres causes restent inconnues.

### Is the original study reproducible?

**Oui, pour cette révision et cette population** mais nous ne confirmons ni leurs causes, ni leurs résultats sur les 16 autres révisions. Un accord sur le verdict n'est pas un accord sur la cause.

## Replication protocol

### Variability factors

| Facteur | Valeurs | Pourquoi |
|---|---|---|
| Révision nixpkgs | 2017, juin 2020, avril 2023 | Tendance ; régression de 2020. |
| Version de Nix | 2.18.1, 2.19.7, 2.35.2 | 19 dérivations différentes, `nvc`. |
| Nombre de cœurs | tous, 1 | Non-déterminisme par parallélisme. |
| Essais par paquet | 1, 3 | Paquets intermittents. |
| Échantillonnage | simple, stratifié | Petits écosystèmes mal couverts. |
| Taille | 1 200, 5 000 | Précision. |
| Date de build | réelle, forcée | Dates embarquées. |
| Machine | portable, serveur | Ressources, timeouts. |
| Gestionnaire | Nix, Guix | Validité externe. |


## Conclusion

Les chiffres du papier découlent de leurs données Sur 1 200 paquets tirés au hasard à la révision d’avril 2023, 1 154 ont pu être comparés et 1 152
donnent le même verdict que les auteurs. Deux divergent (nvc, déterministe ; virtio_vmmci,
8
intermittent), sans cause identifiée. 46 paquets n’ont pas pu être comparés, avec un biais vers les
paquets non reproductibles chez les auteurs.
Ce travail confirme que leurs verdicts se retrouvent sur une autre machine avec un Nix plus récent,
pour cette révision et cette population. Il ne confirme ni leurs causes, ni leurs résultats sur les
16 autres révisions. Il illustre aussi plusieurs fragilités concrètes d’une reproduction : l’écart de
version d’outil, les ressources limitées et le réseau, et leurs verdicts se retrouvent à 99,83 % sur 1 154 paquets comparables (au minimum 96,0 %). Les causes ne sont pas confirmées, sauf un cas de date embarquée. **Limites** : une révision sur 17, une machine, Nix 2.35 contre 2.18/2.19, un seul essai par paquet, population restreinte, 46 non comparables biaisés vers les paquets non reproductibles chez les auteurs. **Suite** : `nix-diff` sur les 19 dérivations, test avec un Nix proche de 2.18, recherche de dates en secondes, exécution de la réplication. je vous conseille de lire le rapport
