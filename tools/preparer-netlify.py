"""Prépare le dossier à glisser dans Netlify (Deploys), et son .zip.

Usage (depuis la racine du dépôt) :
    python3 tools/preparer-netlify.py

Résultat :
    livraison/velora-netlify/      ← le dossier à glisser dans Netlify → le site → Deploys
    livraison/velora-netlify.zip   ← le même dossier compressé (à décompresser avant de le glisser)

Ce que fait le script :
  - copie uniquement les fichiers du site (sans tools/, README.md, .git…) ;
  - écrit dans sw.js un numéro de version calculé sur le contenu du site : à chaque changement,
    l'app installée détecte la nouvelle version et propose « Mettre à jour » ;
  - contrôle les liens internes avant de préparer le dossier.
"""
import hashlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
LIVRAISON = RACINE / "livraison"
DOSSIER = LIVRAISON / "velora-netlify"
ARCHIVE = LIVRAISON / "velora-netlify.zip"

EXCLUS = {".git", ".gitignore", ".github", "tools", "docs", "README.md", "livraison", "node_modules", "__pycache__",
          ".DS_Store", "Thumbs.db"}


def fichiers_du_site():
    for chemin in sorted(RACINE.rglob("*")):
        relatif = chemin.relative_to(RACINE)
        if any(partie in EXCLUS for partie in relatif.parts) or not chemin.is_file():
            continue
        yield relatif


def main():
    controle = subprocess.run([sys.executable, str(RACINE / "tools" / "verifier-liens.py")])
    if controle.returncode != 0:
        sys.exit("Liens cassés : dossier non préparé.")

    fichiers = list(fichiers_du_site())
    empreinte = hashlib.sha256()
    for relatif in fichiers:
        empreinte.update(str(relatif).encode())
        empreinte.update((RACINE / relatif).read_bytes())
    version = empreinte.hexdigest()[:12]

    if DOSSIER.exists():
        shutil.rmtree(DOSSIER)
    for relatif in fichiers:
        cible = DOSSIER / relatif
        cible.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RACINE / relatif, cible)

    sw = DOSSIER / "sw.js"
    texte = sw.read_text(encoding="utf-8")
    if 'const VERSION = "dev";' not in texte:
        sys.exit('sw.js : la ligne const VERSION = "dev"; est introuvable.')
    sw.write_text(texte.replace('const VERSION = "dev";', f'const VERSION = "{version}";'), encoding="utf-8")

    if ARCHIVE.exists():
        ARCHIVE.unlink()
    with zipfile.ZipFile(ARCHIVE, "w", zipfile.ZIP_DEFLATED) as z:
        for chemin in sorted(DOSSIER.rglob("*")):
            if chemin.is_file():
                z.write(chemin, Path("velora-netlify") / chemin.relative_to(DOSSIER))

    taille = sum(f.stat().st_size for f in DOSSIER.rglob("*") if f.is_file())
    print(f"{len(fichiers)} fichiers, {taille / 1e6:.1f} Mo, version {version}")
    print(f"Dossier à glisser dans Netlify : {DOSSIER.relative_to(RACINE)}/")
    print(f"Archive : {ARCHIVE.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
