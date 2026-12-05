// Génère assets/img/og-velora.jpg (1200×630), l'image affichée quand on partage le lien du site.
// Usage, depuis la racine du dépôt : node tools/image-partage.mjs
// Nécessite Playwright (Chromium). Polices et images du site uniquement, rien de téléchargé.
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import { resolve, join } from "node:path";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";

const { chromium } = createRequire(import.meta.url)("playwright"); // installé globalement ou dans le projet
const racine = resolve(import.meta.dirname, "..");
const url = (chemin) => pathToFileURL(resolve(racine, chemin)).href;

const html = `<!doctype html>
<html lang="fr-CH"><head><meta charset="utf-8"><style>
@font-face { font-family: "Newsreader"; src: url("${url("assets/fonts/newsreader-latin-opsz-400-500.woff2")}") format("woff2"); font-weight: 400 500; }
@font-face { font-family: "Schibsted Grotesk"; src: url("${url("assets/fonts/schibsted-grotesk-latin-400-600.woff2")}") format("woff2"); font-weight: 400 600; }
* { box-sizing: border-box; margin: 0; }
body { width: 1200px; height: 630px; display: grid; grid-template-columns: 500px 700px; background: #F4F1EA; color: #141210; font-family: "Schibsted Grotesk", Arial, sans-serif; }
.texte { padding: 56px 48px 56px 64px; display: flex; flex-direction: column; border-right: 1px solid #D9D3C7; }
.marque { display: flex; align-items: center; gap: 14px; }
.marque img { width: 56px; height: 56px; }
.marque span { font-size: 17px; font-weight: 600; letter-spacing: .24em; }
h1 { margin-top: 64px; font-family: "Newsreader", Georgia, serif; font-optical-sizing: auto; font-weight: 400; font-size: 76px; line-height: .98; letter-spacing: -.02em; }
h1 em { font-style: normal; color: #926216; }
.bas { margin-top: auto; padding-top: 22px; border-top: 1px solid #D9D3C7; font-size: 21px; line-height: 1.4; color: #5F5A52; }
.bas strong { display: block; color: #926216; font-weight: 500; }
.image { position: relative; overflow: hidden; background: #F4F1EA; }
/* Le rendu est déjà sur fond papier (tools/media.py) : jamais de blanc pur */
.image img { width: 100%; height: 100%; object-fit: cover; }
.etiquette { position: absolute; font-size: 14px; font-weight: 500; letter-spacing: .1em; text-transform: uppercase; padding: 8px 12px; }
.promesse { top: 20px; right: 20px; background: #141210; color: #F4F1EA; }
.exemple { bottom: 20px; left: 20px; background: #FAF8F3; color: #5F5A52; border: 1px solid #D9D3C7; }
</style></head><body>
<div class="texte">
  <div class="marque"><img src="${url("assets/img/logo-symbole-192.webp")}" alt=""><span>VELORA</span></div>
  <h1>Vos photos deviennent une <em>visite</em>.</h1>
  <p class="bas">Vidéo de visite et rendus 3D, sans shooting.<strong>Suisse romande · Dès CHF 50.–</strong></p>
</div>
<div class="image">
  <img src="${url("assets/img/rendu-appartement-1290.webp")}" alt="">
  <span class="etiquette promesse">Seule la caméra bouge</span>
  <span class="etiquette exemple">Exemple</span>
</div>
</body></html>`;

const navigateur = await chromium.launch();
const page = await navigateur.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
// Page écrite dans un fichier temporaire : une page file:// peut charger les polices et images locales.
const dossier = mkdtempSync(join(tmpdir(), "velora-og-"));
const fichier = join(dossier, "og.html");
writeFileSync(fichier, html);
await page.goto(pathToFileURL(fichier).href, { waitUntil: "load" });
await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: resolve(racine, "assets/img/og-velora.jpg"), type: "jpeg", quality: 86 });
await navigateur.close();
rmSync(dossier, { recursive: true, force: true });
console.log("écrit assets/img/og-velora.jpg");
