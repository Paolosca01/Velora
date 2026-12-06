"""Génère les médias du site à partir de tools/sources/.

Usage : python3 tools/media.py   (depuis la racine du dépôt)
Nécessite Pillow (avec AVIF) et numpy.

Aucune vidéo n'est fabriquée ici : les vidéos d'exemple seront ajoutées quand elles existeront
(voir README.md). Le logo et les icônes sont produits par tools/logo.py et tools/logo-png.mjs.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "sources"
IMG = ROOT / "assets" / "img"
IMG.mkdir(parents=True, exist_ok=True)


def save_web(im, stem, widths, q_avif=52, q_webp=80):
    """Enregistre une image en AVIF et WebP à plusieurs largeurs."""
    out = []
    for w in widths:
        h = round(im.height * w / im.width)
        r = im.resize((w, h), Image.Resampling.LANCZOS) if w != im.width else im
        r.save(IMG / f"{stem}-{w}.avif", "AVIF", quality=q_avif, speed=4)
        r.save(IMG / f"{stem}-{w}.webp", "WEBP", quality=q_webp, method=6)
        out.append((w, h))
    return out


# ---------------------------------------------------------------- rendus
appart = Image.open(SRC / "rendu-appartement.jpg").convert("RGB").crop((0, 22, 1290, 983))  # bande noire retirée
maison = Image.open(SRC / "rendu-maison.jpg").convert("RGB")
save_web(appart, "rendu-appartement", (640, 960, 1290))
save_web(maison, "rendu-maison", (640, 960, 1290))

# Galerie du mini-site : cadrages dans le rendu de l'appartement (4:3)
galerie = {
    "sejour": (600, 560, 520),
    "cuisine": (470, 330, 500),
    "chambre": (960, 450, 500),
    "salle-de-bains": (740, 250, 460),
    "balcon": (850, 760, 480),
    "chambre-2": (420, 690, 500),
}
for nom, (cx, cy, w) in galerie.items():
    h = w * 3 / 4
    x0 = max(0, min(appart.width - w, cx - w / 2))
    y0 = max(0, min(appart.height - h, cy - h / 2))
    c = appart.crop((round(x0), round(y0), round(x0 + w), round(y0 + h)))
    save_web(c, f"galerie-{nom}", (480, 640))

# ---------------------------------------------------------------- visite du mini-site
# Image 16:9 de l'emplacement « Vidéo d'exemple bientôt disponible » (mini-site et aperçu de l'accueil).
ASPECT = 16 / 9
for ow in (854, 1280):
    oh = round(ow / ASPECT / 2) * 2
    h = appart.width / ASPECT
    y0 = (appart.height - h) / 2
    fr = appart.transform((ow, oh), Image.Transform.EXTENT, (0, y0, appart.width, y0 + h), Image.Resampling.BICUBIC)
    fr.save(IMG / f"visite-appartement-photo-{ow}.avif", "AVIF", quality=55, speed=4)
    fr.save(IMG / f"visite-appartement-photo-{ow}.webp", "WEBP", quality=82, method=6)

# ---------------------------------------------------------------- rendu détouré (accueil)
# Fond blanc d'origine retiré : remplissage depuis les bords (pixels presque blancs reliés au bord),
# puis bord adouci sur 3 px et couleur « dé-mélangée » du blanc, pour éviter tout liseré clair.
import numpy as np
from PIL import ImageDraw, ImageFilter

a = np.asarray(appart).astype(float)
mn = a.min(2)
masque = Image.fromarray(np.where(mn >= 238, 255, 0).astype("uint8"), "L").copy()
for coin in [(0, 0), (masque.width - 1, 0), (0, masque.height - 1), (masque.width - 1, masque.height - 1)]:
    if masque.getpixel(coin) == 255:
        ImageDraw.floodfill(masque, coin, 128)
fond = np.asarray(masque) == 128
autour = np.asarray(Image.fromarray((fond * 255).astype("uint8")).filter(ImageFilter.MaxFilter(7))) > 0
bande = autour & ~fond
alpha = np.ones(mn.shape)
alpha[fond] = 0
alpha[bande] = np.clip((252 - mn[bande]) / 60, 0, 1)
rgb = a.copy()
m = bande & (alpha > 0.02)
rgb[m] = np.clip((a[m] - (1 - alpha[..., None][m]) * 255) / alpha[..., None][m], 0, 255)
detoure = Image.fromarray(np.dstack([rgb, alpha * 255]).round().astype("uint8"), "RGBA")
detoure = detoure.crop(detoure.getbbox())
for w in (640, 960, 1200):
    h = round(detoure.height * w / detoure.width)
    r = detoure.resize((w, h), Image.Resampling.LANCZOS)
    r.save(IMG / f"accueil-detoure-{w}.avif", "AVIF", quality=60, speed=4)
    r.save(IMG / f"accueil-detoure-{w}.webp", "WEBP", quality=82, method=6)
    print("détouré", w, h)

print("Médias générés.")
