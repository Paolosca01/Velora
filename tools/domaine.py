"""Applique le domaine définitif du site Velora.

Usage (depuis la racine du dépôt) :
    python3 tools/domaine.py https://velora.ch

Ce que fait le script (on peut le relancer sans risque, par ex. après tools/pages.py) :
  - lien canonique sur chaque page (sauf 404.html, servie à n'importe quelle adresse) ;
  - og:url et image de partage en adresse complète (exigé par Facebook, LinkedIn, WhatsApp…) ;
  - adresse du site et logo dans les données structurées (JSON-LD) de l'accueil ;
  - sitemap.xml (pages indexables uniquement : ni merci/, ni 404, ni l'exemple fictif) ;
  - robots.txt (tout est autorisé, moteurs de recherche et assistants IA compris) et llms.txt.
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
    ("exemple-de-bien/index.html", "/exemple-de-bien/", False),  # exemple fictif : non indexé
    ("merci/index.html", "/merci/", False),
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
        "# Velora : toutes les pages publiques peuvent être explorées et indexées,\n"
        "# par les moteurs de recherche comme par les assistants IA.\n"
        "# La page de remerciement et la page 404 portent une balise noindex\n"
        "# (elles ne sont pas bloquées ici, sinon les robots ne verraient pas cette balise).\n"
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        "# Robots d'assistants IA, autorisés explicitement (la règle * ci-dessus suffit déjà).\n"
        "User-agent: GPTBot\n"
        "User-agent: OAI-SearchBot\n"
        "User-agent: ChatGPT-User\n"
        "User-agent: ClaudeBot\n"
        "User-agent: Claude-SearchBot\n"
        "User-agent: Claude-User\n"
        "User-agent: PerplexityBot\n"
        "User-agent: Google-Extended\n"
        "User-agent: Applebot-Extended\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {base}/sitemap.xml\n", encoding="utf-8")
    print("écrit robots.txt")

    llms = RACINE / "llms.txt"
    if llms.exists():
        texte = re.sub(r"https://[a-z0-9.-]+\.[a-z]{2,}/", base + "/", llms.read_text(encoding="utf-8"))
        llms.write_text(texte, encoding="utf-8")
        print("mis à jour llms.txt")


def json_ld(s, base):
    motif = re.compile(r'(<script type="application/ld\+json">\s*)(\{.*?\})(\s*</script>)', re.S)
    m = motif.search(s)
    if not m:
        return s
    donnees = json.loads(m.group(2))
    donnees["@id"] = base + "/#entreprise"
    donnees["url"] = base + "/"
    donnees["image"] = base + "/assets/img/og-velora.jpg"
    donnees["logo"] = base + "/assets/img/icon-512.png"
    texte = json.dumps(donnees, ensure_ascii=False, indent=2)
    return s[:m.start(2)] + texte + s[m.end(2):]


if __name__ == "__main__":
    print(f"Domaine appliqué le {date.today():%d.%m.%Y}")
    main()
