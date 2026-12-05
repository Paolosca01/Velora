"""Télécharge les tuiles vectorielles OpenStreetMap (OpenFreeMap, sans clé ni compte) autour du quartier.

Usage : python3 tools/cartes/tuiles.py <dossier> [ouest sud est nord]
Par défaut : Lausanne, Sous-Gare (exemple de mini-site). Zoom 14 (le plus détaillé du schéma OpenMapTiles).
Les tuiles ne servent qu'à générer la carte : elles ne sont jamais mises en ligne ni chargées par les visiteurs.
Données © les contributeurs d'OpenStreetMap (ODbL) : la mention « © OpenStreetMap » doit rester visible sur la carte.
"""
import json
import math
import sys
import urllib.request
from pathlib import Path

dossier = Path(sys.argv[1])
ouest, sud, est, nord = map(float, sys.argv[2:6]) if len(sys.argv) >= 6 else (6.605, 46.500, 6.648, 46.524)
Z = 14
ENTETES = {"User-Agent": "generateur-carte-statique/1.0"}


def tuile(lon, lat):
    n = 2 ** Z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


def lit(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=ENTETES), timeout=30).read()


modele = json.loads(lit("https://tiles.openfreemap.org/planet"))["tiles"][0]
dossier.mkdir(parents=True, exist_ok=True)
(x0, y0), (x1, y1) = tuile(ouest, nord), tuile(est, sud)
for x in range(x0, x1 + 1):
    for y in range(y0, y1 + 1):
        f = dossier / f"{Z}-{x}-{y}.pbf"
        f.write_bytes(lit(modele.replace("{z}", str(Z)).replace("{x}", str(x)).replace("{y}", str(y))))
        print(f.name, f.stat().st_size, "octets")
