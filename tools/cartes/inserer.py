"""Insère les cartes générées dans les pages du site (à relancer après chaque régénération).

Usage : python3 tools/cartes/inserer.py <theme clair|encre> <dossier des cartes générées>

Le dossier doit contenir :
  romandie.svg               (tools/cartes/romandie.mjs)
  quartier-page.svg          (tools/cartes/quartier.mjs, sortie « dans la page »)
  quartier-image.svg         (tools/cartes/quartier.mjs, sortie « image »)
  et tools/cartes/quartier-reperes.json doit être à jour (même script).

Ce que fait le script, et rien d'autre :
  · index.html, section 10 : remplace le SVG de la Suisse romande ;
  · index.html, section 05 : la vignette du mini-site utilise assets/img/carte-quartier.svg (copiée ici) ;
  · exemple-de-bien/index.html : remplace la carte du quartier et la liste des repères à pied ;
  · ajoute ou retire les classes de thème sombre (zone-carte-encre, apercu-carte-encre, ms-carte-encre).
"""
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
theme, dossier = sys.argv[1], Path(sys.argv[2])
assert theme in ("clair", "encre"), "Thème : clair ou encre"
encre = theme == "encre"


def remplace_ligne(texte, marque, nouvelle):
    """Remplace l'unique ligne qui contient `marque` (les SVG sont sur une seule ligne)."""
    lignes = texte.split("\n")
    idx = [i for i, l in enumerate(lignes) if marque in l]
    assert len(idx) == 1, f"{marque} : {len(idx)} lignes trouvées"
    retrait = re.match(r"\s*", lignes[idx[0]]).group(0)
    lignes[idx[0]] = retrait + nouvelle
    return "\n".join(lignes)


def classe_theme(texte, base, modificateur):
    """class="<base>…" → base, avec ou sans le modificateur de thème sombre."""
    motif = re.compile(r'class="(' + re.escape(base) + r')((?: [\w-]+)*)"')
    def remplace(m):
        autres = [c for c in m.group(2).split() if c != modificateur]
        return 'class="' + " ".join([m.group(1)] + autres + ([modificateur] if encre else [])) + '"'
    nouveau, n = motif.subn(remplace, texte, count=1)
    assert n == 1, f"classe {base} introuvable"
    return nouveau


# Accueil
p = RACINE / "index.html"
t = p.read_text()
t = remplace_ligne(t, 'class="carte-romandie', (dossier / "romandie.svg").read_text().strip())
t = classe_theme(t, "zone-carte", "zone-carte-encre")
t = classe_theme(t, "apercu-carte", "apercu-carte-encre")
p.write_text(t)
(RACINE / "assets/img/carte-quartier.svg").write_text((dossier / "quartier-image.svg").read_text())

# Exemple de mini-site
p = RACINE / "exemple-de-bien/index.html"
t = p.read_text()
t = remplace_ligne(t, 'class="carte-quartier',
                   (dossier / "quartier-page.svg").read_text().strip()
                   + '<span class="badge-exemple" aria-hidden="true">Exemple</span>')
t = classe_theme(t, "ms-carte", "ms-carte-encre")
reperes = json.loads((RACINE / "tools/cartes/quartier-reperes.json").read_text())
items = "".join(
    f'\n          <li><span>{r["nom"]}</span><span class="ms-reperes-temps">{r["minutes"]}&nbsp;min à pied</span></li>'
    for r in reperes)
t, n = re.subn(r'(<ol class="ms-reperes" aria-label="Repères à pied">).*?(\n        </ol>)',
               lambda m: m.group(1) + items + m.group(2), t, count=1, flags=re.S)
assert n == 1, "liste des repères introuvable"
p.write_text(t)
print("Cartes insérées (thème " + theme + ").")
