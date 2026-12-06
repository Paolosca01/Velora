/* Velora — service worker : app installable, rapide et utile hors ligne.

   - Pages HTML : réseau d'abord (au plus 4 s si une copie existe), puis copie en cache, sinon offline.html.
   - CSS, JS, polices, images : copie en cache d'abord, mise à jour en arrière-plan.
   - Jamais interceptés : envois de formulaire (POST), autres sites, lectures partielles (vidéos).
   - Caches versionnés : à l'activation d'une nouvelle version, les anciens caches sont supprimés.
   - Mise à jour : la nouvelle version attend que la page la demande (bandeau « Mettre à jour »).

   VERSION est remplacée automatiquement à chaque préparation du dossier Netlify (tools/preparer-netlify.py),
   qui remplace aussi chaque « ?v=… » des CSS et JS (ici et dans les pages) par l'empreinte du fichier :
   un fichier modifié change d'adresse, l'ancienne copie en cache n'est donc jamais servie avec une page neuve. */
"use strict";

const VERSION = "dev";
const PREFIXE = "velora-";
const CACHE_PAGES = PREFIXE + "pages-" + VERSION;
const CACHE_FICHIERS = PREFIXE + "fichiers-" + VERSION;
const MAX_FICHIERS = 120; // au-delà, les fichiers vus le plus anciennement sont retirés (hors fichiers de base)
const DELAI_RESEAU = 4000; // ms avant d'afficher la copie d'une page si le réseau traîne

const PAGE_HORS_LIGNE = "offline.html";
// Mis en cache dès l'installation. Chemins relatifs à la racine du site.
const PAGES = [
  "./",
  "app/",
  "conditions-generales/",
  "confidentialite/",
  "mentions-legales/",
  "design-system/",
  "offline.html"
];
const FICHIERS = [
  "assets/css/tokens.css?v=6",
  "assets/css/site.css?v=6",
  "assets/js/site.js?v=6",
  "assets/fonts/anton-latin-400-normal.woff2",
  "assets/fonts/archivo-latin-wght-normal.woff2",
  "assets/fonts/herr-von-muellerhoff-latin-400-normal.woff2",
  "assets/img/logo/velora-horizontal-petit.svg",
  "assets/img/logo/velora-vertical-sable.svg",
  "favicon.svg",
  "favicon.ico",
  "manifest.webmanifest",
  "assets/img/icon-192.png"
];
const TYPES_FICHIERS = ["style", "script", "font", "image", "manifest"];
const EXTENSIONS_FICHIERS = /\.(css|js|woff2|svg|png|jpe?g|webp|avif|ico|webmanifest)$/i;

const adresse = (chemin) => new URL(chemin, self.registration.scope).href;
const DE_BASE = new Set(FICHIERS.map(adresse));

/* ---------- Installation : copie des pages principales, du design system, des polices et du logo ---------- */
self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const pages = await caches.open(CACHE_PAGES);
    await pages.addAll(PAGES.map((p) => new Request(adresse(p), { cache: "no-cache" })));
    const fichiers = await caches.open(CACHE_FICHIERS);
    await fichiers.addAll(FICHIERS.map((f) => new Request(adresse(f), { cache: "no-cache" })));
  })());
});

/* ---------- Activation : suppression des caches des versions précédentes ---------- */
self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    const garder = [CACHE_PAGES, CACHE_FICHIERS];
    for (const nom of await caches.keys()) {
      if (nom.startsWith(PREFIXE) && !garder.includes(nom)) await caches.delete(nom);
    }
    if (self.registration.navigationPreload) await self.registration.navigationPreload.enable();
    await self.clients.claim();
  })());
});

/* ---------- La page demande la mise à jour (bouton « Mettre à jour ») ---------- */
self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "MISE_A_JOUR") self.skipWaiting();
});

/* ---------- Requêtes ---------- */
self.addEventListener("fetch", (event) => {
  const requete = event.request;
  if (requete.method !== "GET") return; // formulaires et autres envois : jamais interceptés
  const url = new URL(requete.url);
  if (url.origin !== self.location.origin) return; // autres sites : jamais
  if (requete.headers.has("range")) return; // vidéos (lecture partielle) : laissées au navigateur

  if (requete.mode === "navigate") {
    const reseau = pageDepuisReseau(event);
    event.waitUntil(reseau.then(() => {}, () => {}));
    event.respondWith(page(requete, reseau));
    return;
  }
  if (TYPES_FICHIERS.includes(requete.destination) || EXTENSIONS_FICHIERS.test(url.pathname)) {
    event.respondWith(fichier(event));
  }
});

// Adresse d'une page sans paramètres (?utm…) : une seule copie par page.
function cleDePage(urlTexte) {
  const url = new URL(urlTexte);
  url.search = "";
  url.hash = "";
  return url.href;
}

async function pageDepuisReseau(event) {
  const preparee = await event.preloadResponse;
  const reponse = preparee || await fetch(event.request);
  // Seules les vraies pages (200, même site) sont copiées ; les redirections et erreurs passent telles quelles.
  if (reponse.ok && reponse.type === "basic" && !reponse.redirected) {
    const cache = await caches.open(CACHE_PAGES);
    await cache.put(cleDePage(event.request.url), reponse.clone());
  }
  return reponse;
}

async function copieDePage(urlTexte) {
  const cache = await caches.open(CACHE_PAGES);
  const cle = cleDePage(urlTexte);
  const essais = [cle];
  const url = new URL(cle);
  if (url.pathname.endsWith("/index.html")) essais.push(cle.replace(/index\.html$/, ""));
  else if (!url.pathname.endsWith("/") && !/\.[a-z0-9]+$/i.test(url.pathname)) essais.push(cle + "/");
  for (const essai of essais) {
    const copie = await cache.match(essai);
    if (copie) return copie;
  }
  return null;
}

const TROP_LONG = Symbol("délai dépassé");
function apres(ms) {
  return new Promise((resoudre) => setTimeout(() => resoudre(TROP_LONG), ms));
}

async function page(requete, reseau) {
  // Réseau d'abord ; s'il échoue, ou s'il traîne et qu'une copie existe, on affiche la copie
  // (le réseau la met quand même à jour en arrière-plan).
  let reponse = null;
  try {
    reponse = await Promise.race([reseau, apres(DELAI_RESEAU)]);
  } catch (e) {
    reponse = null;
  }
  if (reponse && reponse !== TROP_LONG) return reponse;
  const copie = await copieDePage(requete.url);
  if (copie) return copie;
  try {
    return await reseau; // pas de copie : on attend quand même le réseau
  } catch (e) {
    const horsLigne = await caches.match(adresse(PAGE_HORS_LIGNE));
    return horsLigne || new Response("Vous êtes hors ligne.", {
      status: 503,
      headers: { "Content-Type": "text/plain; charset=utf-8" }
    });
  }
}

async function limiter(cache) {
  const cles = await cache.keys();
  let enTrop = cles.length - MAX_FICHIERS;
  for (const cle of cles) {
    if (enTrop <= 0) break;
    if (DE_BASE.has(cle.url)) continue;
    await cache.delete(cle);
    enTrop -= 1;
  }
}

async function fichier(event) {
  const requete = event.request;
  const cache = await caches.open(CACHE_FICHIERS);
  const copie = await cache.match(requete);
  const reseau = fetch(requete).then((reponse) => {
    if (reponse.ok && reponse.type === "basic") {
      const double = reponse.clone();
      event.waitUntil(cache.put(requete, double).then(() => limiter(cache)).catch(() => {}));
    }
    return reponse;
  });
  if (copie) {
    event.waitUntil(reseau.then(() => {}, () => {})); // mise à jour en arrière-plan
    return copie;
  }
  try {
    return await reseau;
  } catch (e) {
    return Response.error();
  }
}
