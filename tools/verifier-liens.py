"""Contrôle les liens internes du site Velora avant une mise en ligne.

Usage (depuis la racine du dépôt) :
    python3 tools/verifier-liens.py

Vérifie dans chaque page HTML : liens, ancres (#…), images, srcset, vidéos, affiches, polices et
fichiers appelés par le CSS ou le manifeste. Les liens externes sont listés sans être appelés.
Code de sortie 1 s'il y a un lien cassé.
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

RACINE = Path(__file__).resolve().parent.parent
ATTRIBUTS = {"href", "src", "poster", "data-src", "data-src-hd", "data-src-sd", "data-grande", "data-grande-avif", "action"}


class Lecteur(HTMLParser):
    def __init__(self):
        super().__init__()
        self.liens, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        for nom, valeur in attrs:
            if valeur is None:
                continue
            if nom == "id":
                self.ids.add(valeur)
            elif nom in ATTRIBUTS:
                self.liens.append(valeur)
            elif nom == "srcset":
                self.liens += [p.strip().split(" ")[0] for p in valeur.split(",") if p.strip()]


def lire(page):
    lecteur = Lecteur()
    lecteur.feed(page.read_text(encoding="utf-8"))
    return lecteur


def cible(page, lien):
    """Fichier visé par un lien interne, et ancre éventuelle."""
    morceaux = urlsplit(lien)
    chemin = unquote(morceaux.path)
    if not chemin:
        return page, morceaux.fragment
    base = RACINE if chemin.startswith("/") else page.parent
    fichier = (base / chemin.lstrip("/")).resolve()
    if chemin.endswith("/") or fichier.is_dir():
        fichier = fichier / ("index.html" if (fichier / "index.html").exists() else "index.php")
    return fichier, morceaux.fragment


def main():
    pages = sorted(p for p in RACINE.rglob("*.html") if not {"tools", "node_modules", "livraison"} & set(p.relative_to(RACINE).parts))
    cache, casses, externes = {}, [], set()
    for page in pages:
        for lien in lire(page).liens:
            if re.match(r"^(https?:|mailto:|tel:|data:|javascript:)", lien):
                if lien.startswith("http"):
                    externes.add(lien)
                continue
            # 404.html est servie à n'importe quelle adresse : ses liens partent de la racine.
            fichier, ancre = cible(page, lien)
            if not fichier.exists():
                casses.append(f"{page.relative_to(RACINE)} → {lien} (fichier absent)")
                continue
            if ancre and fichier.suffix == ".html":
                ids = cache.setdefault(fichier, lire(fichier).ids)
                if ancre not in ids:
                    casses.append(f"{page.relative_to(RACINE)} → {lien} (ancre #{ancre} absente)")

    # Fichiers appelés par la feuille de style et le manifeste.
    css = RACINE / "assets/css/site.css"
    for url in re.findall(r'url\("?([^")]+)"?\)', css.read_text(encoding="utf-8")):
        if not url.startswith("data:") and not (css.parent / url).resolve().exists():
            casses.append(f"assets/css/site.css → {url} (fichier absent)")
    # Manifeste de l'app (icônes et raccourcis, en chemins absolus) et fichiers mis en cache par sw.js.
    manifeste = RACINE / "manifest.webmanifest"
    if manifeste.exists():
        m = json.loads(manifeste.read_text(encoding="utf-8"))
        icones = list(m.get("icons", [])) + [i for r in m.get("shortcuts", []) for i in r.get("icons", [])]
        for icone in icones:
            if not (RACINE / icone["src"].lstrip("/")).exists():
                casses.append(f"manifest.webmanifest → {icone['src']} (fichier absent)")
        for r in m.get("shortcuts", []):
            chemin, _, ancre = r["url"].lstrip("/").partition("#")
            fichier = RACINE / (chemin or "index.html")
            if fichier.is_dir():
                fichier = fichier / "index.html"
            if not fichier.exists() or (ancre and ancre not in cache.setdefault(fichier, lire(fichier).ids)):
                casses.append(f"manifest.webmanifest → {r['url']} (page ou ancre absente)")
    sw = RACINE / "sw.js"
    if sw.exists():
        bloc = re.search(r"const PAGES = \[(.*?)\];\s*const FICHIERS = \[(.*?)\];", sw.read_text(encoding="utf-8"), re.S)
        for chemin in re.findall(r'"([^"]*)"', (bloc.group(1) + bloc.group(2)) if bloc else ""):
            fichier = RACINE / chemin.split("?")[0]
            if chemin in ("./", "") or fichier.is_dir():
                fichier = fichier / "index.html"
            if not fichier.exists():
                casses.append(f"sw.js → {chemin} (fichier absent)")
        versions = set(re.findall(r"\?v=(\d+)", sw.read_text(encoding="utf-8")))
        pages_v = set(re.findall(r"\?v=(\d+)", (RACINE / "index.html").read_text(encoding="utf-8")))
        if versions != pages_v:
            casses.append(f"sw.js : numéro ?v= {sorted(versions)} différent de index.html {sorted(pages_v)}")

    print(f"{len(pages)} pages contrôlées.")
    if externes:
        print("Liens externes (non appelés) :")
        for lien in sorted(externes):
            print("  ", lien)
    if casses:
        print(f"{len(casses)} lien(s) cassé(s) :")
        for c in casses:
            print("  ", c)
        sys.exit(1)
    print("Aucun lien cassé.")


if __name__ == "__main__":
    main()
