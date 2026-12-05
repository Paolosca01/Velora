"""Génère les médias du site à partir de tools/sources/.

Usage : python3 tools/media.py   (depuis la racine du dépôt)
Nécessite Pillow (avec AVIF) et ffmpeg (libx264).

Les vidéos produites ici sont PROVISOIRES : un mouvement de caméra sur les
rendus 3D (rien n'est ajouté ni effacé dans l'image). Remplacez-les par vos
vidéos de démonstration en gardant les mêmes noms de fichiers.
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "sources"
IMG = ROOT / "assets" / "img"
VID = ROOT / "assets" / "video"
IMG.mkdir(parents=True, exist_ok=True)
VID.mkdir(parents=True, exist_ok=True)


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


# ---------------------------------------------------------------- logo
logo = Image.open(SRC / "logo-original.jpg").convert("RGB")
# Symbole seul (maison + V), sans la mention « CREATIVE DESIGN ». Non modifié.
symbole = logo.crop((321, 165, 1021, 865))  # carré 700 px, fond noir d'origine
for s in (96, 192, 288):
    symbole.resize((s, s), Image.Resampling.LANCZOS).save(IMG / f"logo-symbole-{s}.webp", "WEBP", quality=90)
def png_icone(taille, chemin):
    """Icône PNG en palette de 256 couleurs (tramage) : environ deux fois plus légère, sans perte visible."""
    im = symbole.resize((taille, taille), Image.Resampling.LANCZOS)
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(chemin, optimize=True)


png_icone(192, IMG / "icon-192.png")          # manifeste (Android)
png_icone(512, IMG / "icon-512.png")          # manifeste (Android, écran d'accueil)
png_icone(180, ROOT / "apple-touch-icon.png")  # iPhone, iPad
symbole.resize((32, 32), Image.Resampling.LANCZOS).save(ROOT / "favicon.ico", sizes=[(32, 32), (16, 16)])
symbole.resize((32, 32), Image.Resampling.LANCZOS).save(IMG / "favicon-32.png", optimize=True)

# ---------------------------------------------------------------- rendus
PAPIER = (244, 241, 234)  # #F4F1EA, couleur de fond du site


def sur_papier(im):
    """Le fond blanc du rendu prend la couleur papier du site (jamais de blanc pur).
    Teinte uniforme sur toute l'image (mode « produit ») : rien n'est ajouté, effacé ni déplacé."""
    return ImageChops.multiply(im, Image.new("RGB", im.size, PAPIER))


appart = sur_papier(Image.open(SRC / "rendu-appartement.jpg").convert("RGB").crop((0, 22, 1290, 983)))  # bande noire retirée
maison = sur_papier(Image.open(SRC / "rendu-maison.jpg").convert("RGB"))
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

# ---------------------------------------------------------------- vidéos
FPS = 25
ASPECT = 16 / 9


def clamp_view(src, cx, cy, w):
    h = w / ASPECT
    w = min(w, src.width)
    h = min(h, src.height)
    cx = min(max(cx, w / 2), src.width - w / 2)
    cy = min(max(cy, h / 2), src.height - h / 2)
    return cx, cy, w, h


def catmull(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def ease(t):
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def path_frames(points, seconds, closed):
    """points : liste de (cx, cy, largeur). Interpolation en log pour le zoom."""
    pts = [(x, y, math.log(w)) for x, y, w in points]
    n = round(seconds * FPS)
    frames = []
    segs = len(pts) if closed else len(pts) - 1
    for i in range(n):
        g = i / n if closed else ease(i / (n - 1))
        s = g * segs
        k = min(int(s), segs - 1)
        t = s - k
        if closed:
            P = [pts[(k + j - 1) % len(pts)] for j in range(4)]
        else:
            idx = [max(0, min(len(pts) - 1, k + j - 1)) for j in range(4)]
            P = [pts[j] for j in idx]
        x = catmull(P[0][0], P[1][0], P[2][0], P[3][0], t)
        y = catmull(P[0][1], P[1][1], P[2][1], P[3][1], t)
        lw = catmull(P[0][2], P[1][2], P[2][2], P[3][2], t)
        frames.append((x, y, math.exp(lw)))
    return frames


def render(src, frames, out_w, out_path, crf=25):
    out_h = round(out_w / ASPECT / 2) * 2
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{out_w}x{out_h}", "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
        "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(out_path),
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for cx, cy, w in frames:
        cx, cy, w, h = clamp_view(src, cx, cy, w)
        box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        fr = src.transform((out_w, out_h), Image.Transform.EXTENT, box, Image.Resampling.BICUBIC)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    if p.returncode:
        raise SystemExit(f"ffmpeg a échoué pour {out_path}")


def first_frame(src, frame, stem, widths):
    cx, cy, w, h = clamp_view(src, *frame)
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    for ow in widths:
        oh = round(ow / ASPECT / 2) * 2
        fr = src.transform((ow, oh), Image.Transform.EXTENT, box, Image.Resampling.BICUBIC)
        fr.save(IMG / f"{stem}-{ow}.avif", "AVIF", quality=55, speed=4)
        fr.save(IMG / f"{stem}-{ow}.webp", "WEBP", quality=82, method=6)


VIDEOS = {
    # nom : (source, points de passage (cx, cy, largeur), durée, boucle)
    "hero-appartement": (appart, [(645, 480, 1290), (600, 500, 860), (930, 440, 820)], 12, True),
    "exemple-maison": (maison, [(645, 441, 1290), (690, 600, 820), (1010, 600, 760)], 12, True),
    "exemple-appartement": (appart, [(645, 480, 1290), (470, 360, 780), (880, 300, 760)], 12, True),
    "visite-appartement": (appart, [
        (645, 480, 1290), (260, 560, 720), (600, 520, 820), (470, 330, 700),
        (740, 260, 660), (960, 440, 720), (850, 740, 720), (645, 480, 1290)], 26, False),
}

for name, (src, pts, secs, closed) in VIDEOS.items():
    frames = path_frames(pts, secs, closed)
    first_frame(src, pts[0], f"{name}-photo", (854, 1280))
    render(src, frames, 1280, VID / f"{name}-1280.mp4")
    if name != "visite-appartement":
        render(src, frames, 854, VID / f"{name}-854.mp4", crf=26)
    print("vidéo", name, "ok")

print("Médias générés.")
