// Velora — carte du quartier de l'exemple de mini-site (Lausanne, Sous-Gare).
//
// Source : tuiles vectorielles OpenStreetMap servies par OpenFreeMap (schéma OpenMapTiles), zoom 14.
// Les tuiles sont téléchargées à part (voir README.md), puis :
//   NODE_PATH=<node_modules avec d3-geo, @mapbox/vector-tile, pbf> \
//   node tools/cartes/quartier.mjs <dossier des tuiles z-x-y.pbf> <sortie.svg> <sortie-reperes.json>
//
// Le SVG n'utilise que des attributs de présentation (pas de <style>) : il s'affiche aussi bien
// en <img> qu'intégré dans la page, sous une politique CSP stricte.
// Les temps de marche sont calculés sur le réseau des rues et chemins (plus court chemin), à 80 m/min.

import fs from "fs";
import path from "path";
import zlib from "zlib";
import { createRequire } from "module";

const require = createRequire(path.join(process.env.NODE_PATH || ".", "/"));
const { VectorTile } = require("@mapbox/vector-tile");
const Pbf = require("pbf");
const d3 = require("d3-geo");

const [dossier, sortieSvg, sortieJson] = process.argv.slice(2);
if (!dossier || !sortieSvg || !sortieJson) {
  console.error("Usage : node quartier.mjs <tuiles> <sortie.svg> <sortie.json>");
  process.exit(1);
}

// ---------- Réglages ----------
const L = 900, H = 600;                        // viewBox (3:2)
const CENTRE = [6.6262, 46.5137];              // position approximative du bien fictif [lon, lat]
const RAYON_M = 110;                           // rayon du cercle « position approximative »
const VUE = { ouest: 6.6112, est: 6.6412, sud: 46.5052, nord: 46.5190 };
const VITESSE = 80;                            // m/min, marche tranquille
const REPERES = [
  { num: 1, nom: "Gare de Lausanne", lonlat: [6.62917, 46.51700] },
  { num: 2, nom: "Parc de Milan", lonlat: [6.62279, 46.51431] },
  { num: 3, nom: "École de Montriond", lonlat: [6.62375, 46.51604] },
  { num: 4, nom: "Commerces, boulevard de Grancy", lonlat: [6.62899, 46.51537] },
  { num: 5, nom: "Ouchy, bord du lac", lonlat: [6.62700, 46.50600] },
];
// Les trois couleurs du site (assets/css/tokens.css), et aucune autre : parcs et lac en motifs au trait.
const COULEURS = { sable: "#F0E5DB", mocha: "#474329", terreCuite: "#A44A2A" };

// d3-geo travaille sur la sphère : l'anneau extérieur d'un polygone doit tourner dans le sens horaire,
// sinon le polygone couvre « tout le reste du globe ». On remet chaque polygone dans le bon sens.
function orienteD3(g) {
  const polygone = (anneaux) => {
    const aire = d3.geoArea({ type: "Polygon", coordinates: anneaux });
    return aire > 2 * Math.PI ? anneaux.map((a) => a.slice().reverse()) : anneaux;
  };
  if (g.type === "Polygon") return { type: g.type, coordinates: polygone(g.coordinates) };
  if (g.type === "MultiPolygon") return { type: g.type, coordinates: g.coordinates.map(polygone) };
  return g;
}

// ---------- Lecture des tuiles ----------
const entites = [];
for (const f of fs.readdirSync(dossier).filter((n) => n.endsWith(".pbf"))) {
  const [z, x, y] = f.replace(".pbf", "").split("-").map(Number);
  let buf = fs.readFileSync(path.join(dossier, f));
  if (buf[0] === 0x1f && buf[1] === 0x8b) buf = zlib.gunzipSync(buf);
  const vt = new VectorTile(new Pbf(buf));
  for (const nom of ["water", "landcover", "landuse", "park", "transportation"]) {
    const couche = vt.layers[nom];
    if (!couche) continue;
    for (let i = 0; i < couche.length; i++) {
      const g = couche.feature(i).toGeoJSON(x, y, z);
      g.geometry = orienteD3(g.geometry);
      g.couche = nom;
      entites.push(g);
    }
  }
}

// ---------- Simplification (Douglas-Peucker, en mètres) ----------
const KX = 111320 * Math.cos((CENTRE[1] * Math.PI) / 180), KY = 110570;
function versM([lon, lat]) { return [lon * KX, lat * KY]; }
function distSeg(p, a, b) {
  const [px, py] = versM(p), [ax, ay] = versM(a), [bx, by] = versM(b);
  const dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy;
  let t = l2 ? ((px - ax) * dx + (py - ay) * dy) / l2 : 0;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (ax + t * dx), py - (ay + t * dy));
}
function simplifie(pts, tol) {
  if (pts.length < 3) return pts;
  let max = 0, idx = 0;
  for (let i = 1; i < pts.length - 1; i++) {
    const d = distSeg(pts[i], pts[0], pts[pts.length - 1]);
    if (d > max) { max = d; idx = i; }
  }
  if (max <= tol) return [pts[0], pts[pts.length - 1]];
  return simplifie(pts.slice(0, idx + 1), tol).slice(0, -1).concat(simplifie(pts.slice(idx), tol));
}
function simplifieGeom(g, tol) {
  const s = (ligne) => simplifie(ligne, tol);
  const c = g.coordinates;
  switch (g.type) {
    case "LineString": return { type: g.type, coordinates: s(c) };
    case "MultiLineString": return { type: g.type, coordinates: c.map(s) };
    case "Polygon": return { type: g.type, coordinates: c.map(s).filter((r) => r.length >= 4) };
    case "MultiPolygon": return { type: g.type, coordinates: c.map((p) => p.map(s).filter((r) => r.length >= 4)) };
    default: return g;
  }
}

// ---------- Projection ----------
const cadre = { type: "MultiPoint", coordinates: [[VUE.ouest, VUE.sud], [VUE.est, VUE.nord]] };
const projection = d3.geoMercator().fitSize([L, H], cadre);
projection.clipExtent([[-4, -4], [L + 4, H + 4]]);
const trace = d3.geoPath(projection).digits(1);

function dansVue(g) {
  const [[x0, y0], [x1, y1]] = d3.geoBounds(g);
  return !(x1 < VUE.ouest - 0.002 || x0 > VUE.est + 0.002 || y1 < VUE.sud - 0.002 || y0 > VUE.nord + 0.002);
}

function cheminDe(liste, tol, aireMin = 0) {
  return liste.filter(dansVue)
    .filter((e) => !aireMin || trace.area(e.geometry) >= aireMin)
    .map((e) => trace(simplifieGeom(e.geometry, tol)) || "").join("");
}

const p = (e) => e.properties;
const lacs = entites.filter((e) => e.couche === "water" && ["lake", "river", "pond"].includes(p(e).class));
const verts = entites.filter((e) =>
  (e.couche === "landcover" && p(e).class === "grass" && ["park", "garden", "recreation_ground", "grass", "meadow"].includes(p(e).subclass)) ||
  (e.couche === "landcover" && p(e).class === "wood") ||
  (e.couche === "landuse" && ["cemetery", "playground", "pitch"].includes(p(e).class)));
const estTunnel = (e) => p(e).brunnel === "tunnel";
const rues = (classes) => entites.filter((e) => e.couche === "transportation" && classes.includes(p(e).class) && !estTunnel(e));
const ruesMajeures = rues(["motorway", "trunk", "primary", "secondary"]);
const ruesMoyennes = rues(["tertiary"]);
const ruesMineures = rues(["minor", "busway"]);
const chemins = entites.filter((e) => e.couche === "transportation" && p(e).class === "path" &&
  ["pedestrian"].includes(p(e).subclass) && !estTunnel(e));
const rails = entites.filter((e) => e.couche === "transportation" && p(e).class === "rail" && !estTunnel(e));

// ---------- Réseau piéton et temps de marche ----------
const PAS = 8;        // densification des segments (m)
const LIEN = 6;       // rayon de raccordement entre nœuds proches (m)
const marge = 0.004;
const noeuds = [];    // [x, y] en mètres
const voisins = [];   // listes [index, distance]
const grille = new Map();
const cle = (x, y) => Math.floor(x / LIEN) + ":" + Math.floor(y / LIEN);
function ajouteNoeud(x, y) {
  const k = cle(x, y);
  const cellule = grille.get(k);
  if (cellule) for (const i of cellule) if (Math.hypot(noeuds[i][0] - x, noeuds[i][1] - y) < 0.5) return i;
  noeuds.push([x, y]); voisins.push([]);
  const i = noeuds.length - 1;
  (cellule || grille.set(k, []).get(k)).push(i);
  return i;
}
function relie(a, b, d) { if (a !== b) { voisins[a].push([b, d]); voisins[b].push([a, d]); } }
const marchables = entites.filter((e) => e.couche === "transportation" &&
  !["rail", "transit", "ferry", "motorway", "pier", "aerialway"].includes(p(e).class) && p(e).subclass !== "platform");
for (const e of marchables) {
  const g = e.geometry;
  const lignes = g.type === "LineString" ? [g.coordinates] : g.type === "MultiLineString" ? g.coordinates : [];
  for (const ligne of lignes) {
    let prec = null;
    for (let j = 0; j < ligne.length; j++) {
      const [lon, lat] = ligne[j];
      if (lon < VUE.ouest - marge || lon > VUE.est + marge || lat < VUE.sud - marge || lat > VUE.nord + marge) { prec = null; continue; }
      const [x, y] = versM(ligne[j]);
      if (prec) {
        const [px, py] = noeuds[prec.i];
        const d = Math.hypot(x - px, y - py), n = Math.max(1, Math.ceil(d / PAS));
        let a = prec.i;
        for (let k = 1; k <= n; k++) {
          const b = ajouteNoeud(px + ((x - px) * k) / n, py + ((y - py) * k) / n);
          relie(a, b, d / n); a = b;
        }
        prec = { i: a };
      } else {
        prec = { i: ajouteNoeud(x, y) };
      }
    }
  }
}
// Raccorde les nœuds très proches (carrefours coupés par le découpage en tuiles, jonctions en T).
for (let i = 0; i < noeuds.length; i++) {
  const [x, y] = noeuds[i];
  const cx = Math.floor(x / LIEN), cy = Math.floor(y / LIEN);
  for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) {
    for (const j of grille.get(cx + dx + ":" + (cy + dy)) || []) {
      if (j <= i) continue;
      const d = Math.hypot(noeuds[j][0] - x, noeuds[j][1] - y);
      if (d <= LIEN) relie(i, j, d);
    }
  }
}
function plusProche(lonlat) {
  const [x, y] = versM(lonlat);
  let best = -1, bd = Infinity;
  for (let i = 0; i < noeuds.length; i++) {
    const d = Math.hypot(noeuds[i][0] - x, noeuds[i][1] - y);
    if (d < bd) { bd = d; best = i; }
  }
  return [best, bd];
}
function dijkstra(source) {
  const dist = new Float64Array(noeuds.length).fill(Infinity);
  dist[source] = 0;
  // Tas binaire minimal
  const tas = [[0, source]];
  const monte = (i) => { while (i > 0) { const q = (i - 1) >> 1; if (tas[q][0] <= tas[i][0]) break; [tas[q], tas[i]] = [tas[i], tas[q]]; i = q; } };
  const descend = (i) => { for (;;) { let m = i; const a = 2 * i + 1, b = a + 1; if (a < tas.length && tas[a][0] < tas[m][0]) m = a; if (b < tas.length && tas[b][0] < tas[m][0]) m = b; if (m === i) break; [tas[m], tas[i]] = [tas[i], tas[m]]; i = m; } };
  while (tas.length) {
    const [d, u] = tas[0];
    const fin = tas.pop();
    if (tas.length) { tas[0] = fin; descend(0); }
    if (d > dist[u]) continue;
    for (const [v, w] of voisins[u]) {
      const nd = d + w;
      if (nd < dist[v]) { dist[v] = nd; tas.push([nd, v]); monte(tas.length - 1); }
    }
  }
  return dist;
}
const [depart, ecartDepart] = plusProche(CENTRE);
const distances = dijkstra(depart);
const resultats = REPERES.map((r) => {
  const [n, ecart] = plusProche(r.lonlat);
  const metres = distances[n] + ecart + ecartDepart;
  const [cx, cy] = versM(CENTRE), [rx, ry] = versM(r.lonlat);
  const vol = Math.hypot(rx - cx, ry - cy);
  return { ...r, metres: Math.round(metres), vol: Math.round(vol), minutes: Math.max(1, Math.round(metres / VITESSE)) };
});

// ---------- SVG ----------
const [cx, cy] = projection(CENTRE);
const mParPx = (VUE.est - VUE.ouest) * KX / L;
const rayonPx = RAYON_M / mParPx;
const titre = "Exemple : plan du quartier Sous-Gare à Lausanne, avec la position approximative du bien et cinq repères numérotés.";
const marqueurs = resultats.map((r) => {
  const [x, y] = projection(r.lonlat);
  // Groupe intérieur « carte-repere » : la page peut l'agrandir sur petit écran (CSS transform: scale).
  return `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)})"><g class="carte-repere"><circle r="12" fill="${COULEURS.mocha}" stroke="${COULEURS.sable}" stroke-width="2"/>` +
    `<text y="4.5" text-anchor="middle" font-family="Archivo, Arial, Helvetica, sans-serif" font-size="13" font-weight="700" fill="${COULEURS.sable}">${r.num}</text></g></g>`;
}).join("");

const svg = `<svg xmlns="http://www.w3.org/2000/svg" class="carte-quartier" viewBox="0 0 ${L} ${H}" width="${L}" height="${H}" role="img" aria-labelledby="carte-quartier-titre">` +
  `<title id="carte-quartier-titre">${titre}</title>` +
  `<defs>` +
  `<pattern id="q-parc" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r=".9" fill="${COULEURS.mocha}"/></pattern>` +
  `<pattern id="q-lac" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 3H6" stroke="${COULEURS.mocha}" stroke-width=".8"/></pattern>` +
  `<pattern id="q-zone" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><path d="M0 3.5H7" stroke="${COULEURS.terreCuite}" stroke-width="1"/></pattern>` +
  `</defs>` +
  `<rect width="${L}" height="${H}" fill="${COULEURS.sable}"/>` +
  `<path fill="url(#q-parc)" d="${cheminDe(verts, 2.5, 90)}"/>` +
  `<path fill="url(#q-lac)" d="${cheminDe(lacs, 2)}"/>` +
  `<path fill="none" stroke="${COULEURS.mocha}" stroke-width=".7" stroke-dasharray="2 2" stroke-linecap="round" stroke-linejoin="round" d="${cheminDe(chemins, 2)}"/>` +
  `<path fill="none" stroke="${COULEURS.mocha}" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" d="${cheminDe(ruesMineures, 2)}"/>` +
  `<path fill="none" stroke="${COULEURS.mocha}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="${cheminDe(ruesMoyennes, 2)}"/>` +
  `<path fill="none" stroke="${COULEURS.mocha}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" d="${cheminDe(ruesMajeures, 2)}"/>` +
  `<path fill="none" stroke="${COULEURS.mocha}" stroke-width="1.2" stroke-dasharray="6 3" d="${cheminDe(rails, 2)}"/>` +
  `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rayonPx.toFixed(1)}" fill="url(#q-zone)" stroke="${COULEURS.terreCuite}" stroke-width="2.5"/>` +
  marqueurs +
  `</svg>\n`;

fs.writeFileSync(sortieSvg, svg);
fs.writeFileSync(sortieJson, JSON.stringify(resultats, null, 2) + "\n");
console.log(`SVG ${(svg.length / 1024).toFixed(1)} Ko · ${noeuds.length} nœuds`);
for (const r of resultats) console.log(`${r.num}. ${r.nom} : ${r.metres} m par les rues (${r.vol} m à vol d'oiseau) → ${r.minutes} min`);
