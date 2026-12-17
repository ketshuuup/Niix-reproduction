#!/usr/bin/env bash
cd /root/tp4-nix
A=does-functional-package-management-enable-reproducible-builds-at-scale
mkdir -p results /output

echo "=== Partie A (données des auteurs)"
(cd "$A" && for s in rq1_taux rq1_v2 rq1_plot rq2_eco plot_dates; do echo "--- $s"; python3 ../scripts/$s.py; done) | tee results/partie_A.txt

echo "=== Partie B (analyse de nos rebuilds)"
python3 scripts/analyse.py | tee results/analyse_finale.txt
python3 scripts/repartition_eco.py | tee results/repartition_eco.txt
python3 scripts/fig_resultats.py | tee results/fig_resultats.txt

cp results/*.png results/*.txt results/taux_par_date.csv results/rq1_taux.csv /output/ 2>/dev/null
echo "Terminé : sorties dans /output"
