"""Applique le domaine définitif du site Velora.

Usage (depuis la racine du dépôt) :
    python3 tools/domaine.py https://velora-studio.ch

Ce que fait le script (on peut le relancer sans risque, par ex. après tools/pages.py) :
  - lien canonique sur chaque page indexable ;
  - og:url et image de partage en adresse complète (exigé par Facebook, LinkedIn, WhatsApp…) ;
  - adresse du site et logo dans les données structurées (JSON-LD) de l'accueil ;
  - sitemap.xml (pages indexables uniquement) et ligne Sitemap de robots.txt.
"""
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent

# (fichier, chemin public, indexable)
PAGES = [
    ("index.html", "/", True),
    ("conditions-generales/index.html", "/conditions-generales/", True),
    ("confidentialite/index.html", "/confidentialite/", True),
    ("mentions-legales/index.html", "/mentions-legales/", True),
    ("app/index.html", "/app/", True),
    ("exemple-de-bien/index.html", "/exemple-de-bien/", False),  # exemple fictif : non indexé
    ("merci/index.html", "/merci/", False),
    ("design-system/index.html", "/design-system/", False),  # page interne : non indexée
]
PRIORITES = {"/": "1.0"}


def main():
    if len(sys.argv) != 2 or not re.match(r"^https://[a-z0-9.-]+\.[a-z]{2,}$", sys.argv[1].rstrip("/")):
        sys.exit("Usage : python3 tools/domaine.py https://votre-domaine.ch")
    base = sys.argv[1].rstrip("/")

    for fichier, chemin, indexable in PAGES:
        p = RACINE / fichier
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'\n<link rel="canonical"[^>]*>', "", s)
        s = re.sub(r'\n<meta property="og:url"[^>]*>', "", s)
        ajout = ""
        if indexable:
            ajout += f'\n<link rel="canonical" href="{base}{chemin}">'
        if 'property="og:title"' in s:
            ajout += f'\n<meta property="og:url" content="{base}{chemin}">'
        s = re.sub(r'(<meta name="description"[^>]*>)', lambda m: m.group(1) + ajout, s, count=1)
        # Image de partage : adresse complète.
        s = re.sub(r'(<meta property="og:image" content=")(?:\.\./)*(?:https://[^/"]+/)?(assets/img/[^"]+")',
                   lambda m: f"{m.group(1)}{base}/{m.group(2)}", s)
        # Modèle hreflang (commentaire) de l'accueil.
        s = s.replace("https://DOMAINE/", base + "/")
        if fichier == "index.html":
            s = json_ld(s, base)
        p.write_text(s, encoding="utf-8")
        print("mis à jour", fichier)

    # sitemap.xml
    lignes = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for fichier, chemin, indexable in PAGES:
        if not indexable:
            continue
        modif = datetime.fromtimestamp((RACINE / fichier).stat().st_mtime).date().isoformat()
        lignes += ["  <url>", f"    <loc>{base}{chemin}</loc>", f"    <lastmod>{modif}</lastmod>",
                   f"    <priority>{PRIORITES.get(chemin, '0.3')}</priority>", "  </url>"]
    lignes.append("</urlset>")
    (RACINE / "sitemap.xml").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print("écrit sitemap.xml")

    (RACINE / "robots.txt").write_text(
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {base}/sitemap.xml\n", encoding="utf-8")
    print("écrit robots.txt")


def json_ld(s, base):
    motif = re.compile(r'(<script type="application/ld\+json">\s*)(\{.*?\})(\s*</script>)', re.S)
    m = motif.search(s)
    if not m:
        return s
    donnees = json.loads(m.group(2))
    donnees["url"] = base + "/"
    donnees["image"] = base + "/assets/img/og-velora.jpg"
    donnees["logo"] = base + "/assets/img/icon-512.png"
    texte = json.dumps(donnees, ensure_ascii=False, indent=2)
    return s[:m.start(2)] + texte + s[m.end(2):]


if __name__ == "__main__":
    print(f"Domaine appliqué le {date.today():%d.%m.%Y}")
    main()
