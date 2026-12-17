FROM python:3.14-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Versions utilisées pendant le travail : pandas 3.0.4 (matplotlib non figé)
RUN pip install --no-cache-dir pandas==3.0.4 matplotlib==3.11.2 numpy==2.5.5

# Les scripts utilisent ~/tp4-nix : on reproduit ce chemin dans l'image
WORKDIR /root/tp4-nix

# Dépôt des auteurs, au commit utilisé pour le travail
RUN git clone https://gitlab.telecom-paris.fr/julien.malka/does-functional-package-management-enable-reproducible-builds-at-scale.git \
 && cd does-functional-package-management-enable-reproducible-builds-at-scale \
 && git checkout 93663673a99ac5df6d4a964665a542404a06ae26

COPY scripts ./scripts
COPY results ./results

CMD ["bash", "scripts/run_analysis.sh"]
