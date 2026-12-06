// Favicons, icônes d'application et image de partage, rendus avec Chromium (Playwright) depuis les SVG
// de tools/logo.py. Usage, depuis la racine du dépôt :  node tools/logo-png.mjs
import { createRequire } from 'node:module';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

// Playwright est chargé comme module CommonJS (installation globale ou locale).
const { chromium } = createRequire(import.meta.url)('playwright');
const RACINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const url = (p) => 'file://' + path.join(RACINE, p);
const navigateur = await chromium.launch();
const dossierTemp = mkdtempSync(path.join(os.tmpdir(), 'velora-logo-'));

async function rendu(html, largeur, hauteur, sortie, type = 'png') {
  const page = await navigateur.newPage({ viewport: { width: largeur, height: hauteur }, deviceScaleFactor: 1 });
  // La page doit être un fichier local pour pouvoir charger les SVG et la police locaux.
  const fichier = path.join(dossierTemp, 'rendu.html');
  writeFileSync(fichier, html);
  await page.goto('file://' + fichier, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const tampon = await page.screenshot({ type, quality: type === 'jpeg' ? 86 : undefined, omitBackground: false });
  await page.close();
  if (sortie) writeFileSync(path.join(RACINE, sortie), tampon);
  return tampon;
}
const image = (src, taille) =>
  `<!doctype html><style>html,body{margin:0}img{display:block;width:${taille}px;height:${taille}px}</style><img src="${url(src)}">`;

// Icônes carrées
for (const [taille, sortie] of [[180, 'apple-touch-icon.png'], [192, 'assets/img/icon-192.png'], [512, 'assets/img/icon-512.png']]) {
  await rendu(image('assets/img/logo/velora-icone.svg', taille), taille, taille, sortie);
}
// Icône « maskable » de l'app (Android) : symbole dans la zone sûre centrale de 80 %.
await rendu(image('assets/img/logo/velora-icone-maskable.svg', 512), 512, 512, 'assets/img/icon-maskable-512.png');

// favicon.ico : 16, 32 et 48 px (PNG dans un conteneur ICO)
const pngs = [];
for (const t of [16, 32, 48]) pngs.push([t, await rendu(image('favicon.svg', t), t, t, null)]);
const entete = Buffer.alloc(6 + 16 * pngs.length);
entete.writeUInt16LE(0, 0); entete.writeUInt16LE(1, 2); entete.writeUInt16LE(pngs.length, 4);
let decalage = entete.length;
pngs.forEach(([t, png], i) => {
  const o = 6 + 16 * i;
  entete.writeUInt8(t, o); entete.writeUInt8(t, o + 1); entete.writeUInt8(0, o + 2); entete.writeUInt8(0, o + 3);
  entete.writeUInt16LE(1, o + 4); entete.writeUInt16LE(32, o + 6);
  entete.writeUInt32LE(png.length, o + 8); entete.writeUInt32LE(decalage, o + 12);
  decalage += png.length;
});
writeFileSync(path.join(RACINE, 'favicon.ico'), Buffer.concat([entete, ...pngs.map(([, p]) => p)]));

// Image de partage 1200 × 630 : fond sable, logo mocha, étiquettes en petites capitales.
const og = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:Archivo;src:url(${url('assets/fonts/archivo-latin-wght-normal.woff2')}) format('woff2');font-weight:100 900}
html,body{margin:0}
body{width:1200px;height:630px;background:#F0E5DB;color:#474329;font-family:Archivo;position:relative}
.logo{position:absolute;left:50%;top:50%;transform:translate(-50%,-54%);width:640px}
.e{position:absolute;font-size:22px;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
.hg{left:56px;top:48px}.hd{right:56px;top:48px}.bg{left:56px;bottom:48px}.bd{right:56px;bottom:48px}
.filet{position:absolute;left:56px;right:56px;bottom:100px;border-top:2px solid #474329}
</style>
<span class="e hg">Lausanne</span><span class="e hd">Suisse romande</span>
<img class="logo" src="${url('assets/img/logo/velora-horizontal.svg')}" alt="">
<div class="filet"></div>
<span class="e bg">Vidéo de visite et plans 3D</span><span class="e bd">À partir de vos photos</span>`;
await rendu(og, 1200, 630, 'assets/img/og-velora.jpg', 'jpeg');

await navigateur.close();
rmSync(dossierTemp, { recursive: true, force: true });
console.log('Icônes, favicon.ico et image de partage écrits.');
