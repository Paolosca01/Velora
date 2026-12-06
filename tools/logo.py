"""Logo Velora en SVG : symbole (maison + V au trait qui s'entrecroisent) et logotype.

Usage (depuis la racine du dépôt) :
    python3 tools/logo.py
    node tools/logo-png.mjs        # favicons, icônes et image de partage (PNG/JPG)

Le dessin est relevé sur le logo fourni (tools/sources/logo-2026.jpg), au pixel près :
un seul tracé fermé dont le côté gauche du V sort par le bas de la maison.
Coordonnées sur l'axe des traits ; origine au faîte du toit.
Nécessite fontTools et brotli (pip install fonttools brotli) pour le mot VELORA en tracés.
"""
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "assets" / "img" / "logo"
SORTIE.mkdir(parents=True, exist_ok=True)

MOCHA = "#474329"
SABLE = "#F0E5DB"

# Faîte, mur droit, bas droit, pointe du V, haut du V (gauche), creux du V, haut du V (droite),
# bas du côté droit du V, bas gauche de la maison, haut du mur gauche.
TRACE = ("M160 0 L320 81.6 L320 365 L140.1 365 L57.2 99.5 L132.1 99.5 L160 229.7 "
         "L187.9 99.5 L262.8 99.5 L197.1 310 L0 310 L0 81.6 Z")
TRAIT = 7.6           # épaisseur d'origine (7,6 unités pour 365 de haut)
TRAIT_PETIT = 16      # version petites tailles (24 à 63 px) : même dessin, trait renforcé pour rester net
TRAIT_FAVICON = 22    # favicon 16–32 px


def boite(trait):
    """Cadre du symbole, trait et angles compris (onglet du faîte : trait / 2 / sin 63°)."""
    m = trait / 2
    return (-m, -m * 1.123, 320 + 2 * m, 365 + m + m * 1.123)


def symbole_g(couleur, trait):
    # Raccords en onglet (limite 4, valeur par défaut) : le creux du V est biseauté comme sur l'original.
    return (f'<path d="{TRACE}" fill="none" stroke="{couleur}" stroke-width="{trait}" '
            f'stroke-linejoin="miter" stroke-miterlimit="4"/>')


def svg(vb, contenu, titre, fond=None):
    x, y, w, h = vb
    rect = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fond}"/>' if fond else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}" '
            f'role="img" aria-label="{titre}"><title>{titre}</title>{rect}{contenu}</svg>\n')


# ---------- Mot VELORA en tracés (police des titres : Anton) ----------
police = TTFont(RACINE / "assets" / "fonts" / "anton-latin-400-normal.woff2")
glyphes = police.getGlyphSet()
cmap = police.getBestCmap()
hauteur_cap = police["OS/2"].sCapHeight


def mot(texte, hauteur, approche=0.03):
    """Renvoie (chemin SVG, largeur, hauteur) du mot, capitales de `hauteur` unités, ligne de base à y = hauteur."""
    echelle = hauteur / hauteur_cap
    stylo = SVGPathPen(glyphes)
    x = 0.0
    for i, lettre in enumerate(texte):
        nom = cmap[ord(lettre)]
        # Retourne l'axe vertical (police : y vers le haut ; SVG : y vers le bas).
        tp = TransformPen(stylo, (echelle, 0, 0, -echelle, x, hauteur))
        glyphes[nom].draw(tp)
        x += glyphes[nom].width * echelle
        if i < len(texte) - 1:
            x += approche * hauteur
    # Largeur réelle de l'encre (sans les approches de la première et de la dernière lettre).
    bp = BoundsPen(glyphes)
    x2 = 0.0
    for i, lettre in enumerate(texte):
        nom = cmap[ord(lettre)]
        glyphes[nom].draw(TransformPen(bp, (echelle, 0, 0, -echelle, x2, hauteur)))
        x2 += glyphes[nom].width * echelle + (approche * hauteur if i < len(texte) - 1 else 0)
    xmin, _, xmax, _ = bp.bounds
    return stylo.getCommands(), xmin, xmax


def ecrire(nom, contenu):
    (SORTIE / nom).write_text(contenu, encoding="utf-8")
    print("écrit", (SORTIE / nom).relative_to(RACINE))


def symbole(couleur, trait, suffixe, titre="Velora"):
    vb = boite(trait)
    ecrire(f"velora-symbole{suffixe}.svg", svg(vb, symbole_g(couleur, trait), titre))


def horizontal(couleur, suffixe, trait=TRAIT):
    bx, by, bw, bh = boite(trait)
    cap = bh * 0.44                      # hauteur des capitales : 44 % du symbole
    chemin, xmin, xmax = mot("VELORA", cap)
    ecart = bh * 0.2
    dx = bx + bw + ecart - xmin
    dy = by + (bh - cap) / 2 + bh * 0.06  # centré sur le corps de la maison (sous le toit)
    contenu = (symbole_g(couleur, trait)
               + f'<path transform="translate({dx:.2f} {dy:.2f})" d="{chemin}" fill="{couleur}"/>')
    vb = (bx, by, (dx + xmax) - bx, bh)
    ecrire(f"velora-horizontal{suffixe}.svg", svg(vb, contenu, "Velora"))


def vertical(couleur, suffixe):
    bx, by, bw, bh = boite(TRAIT)
    largeur_mot = bw * 1.3
    cap = 100.0
    chemin, xmin, xmax = mot("VELORA", cap)
    cap = cap * largeur_mot / (xmax - xmin)
    chemin, xmin, xmax = mot("VELORA", cap)
    ecart = bh * 0.16
    x0 = bx + bw / 2 - (xmax - xmin) / 2 - xmin
    y0 = by + bh + ecart
    contenu = (symbole_g(couleur, TRAIT)
               + f'<path transform="translate({x0:.2f} {y0:.2f})" d="{chemin}" fill="{couleur}"/>')
    gauche = min(bx, x0 + xmin)
    droite = max(bx + bw, x0 + xmax)
    vb = (gauche, by, droite - gauche, (y0 + cap) - by)
    ecrire(f"velora-vertical{suffixe}.svg", svg(vb, contenu, "Velora"))


symbole(MOCHA, TRAIT, "")
symbole(SABLE, TRAIT, "-sable")
symbole(MOCHA, TRAIT_PETIT, "-petit")
symbole(SABLE, TRAIT_PETIT, "-petit-sable")
horizontal(MOCHA, "")
horizontal(SABLE, "-sable")
horizontal(MOCHA, "-petit", TRAIT_PETIT)          # en-tête du site (symbole de 32 à 40 px de haut)
horizontal(SABLE, "-petit-sable", TRAIT_PETIT)
vertical(MOCHA, "")
vertical(SABLE, "-sable")

# Favicon : carré sable, symbole mocha au trait renforcé, centré.
bx, by, bw, bh = boite(TRAIT_FAVICON)
cote = bh * 1.16
cx, cy = bx + bw / 2, by + bh / 2
vb = (cx - cote / 2, cy - cote / 2, cote, cote)
(RACINE / "favicon.svg").write_text(svg(vb, symbole_g(MOCHA, TRAIT_FAVICON), "Velora", fond=SABLE), encoding="utf-8")
print("écrit favicon.svg")

# Icône d'application (iPhone, Android) : carré sable plein, symbole mocha à 60 % de la hauteur.
TRAIT_ICONE = 11
bx, by, bw, bh = boite(TRAIT_ICONE)
cote = bh / 0.6
cx, cy = bx + bw / 2, by + bh / 2
vb = (cx - cote / 2, cy - cote / 2, cote, cote)
ecrire("velora-icone.svg", svg(vb, symbole_g(MOCHA, TRAIT_ICONE), "Velora", fond=SABLE))

# Icône « maskable » (Android découpe l'icône en cercle, carré arrondi…) : même dessin, fond sable,
# symbole entier dans la zone sûre, le cercle central de 80 % (cadre du symbole à 52 % de la hauteur).
bx, by, bw, bh = boite(TRAIT_ICONE)
cote = bh / 0.52
cx, cy = bx + bw / 2, by + bh / 2
vb = (cx - cote / 2, cy - cote / 2, cote, cote)
ecrire("velora-icone-maskable.svg", svg(vb, symbole_g(MOCHA, TRAIT_ICONE), "Velora", fond=SABLE))
