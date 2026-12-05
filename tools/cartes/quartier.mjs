// Velora — carte du quartier pour le mini-site d'un bien (exemple : Lausanne, Sous-Gare).
//
// Données : © les contributeurs d'OpenStreetMap, tuiles vectorielles OpenFreeMap (schéma OpenMapTiles), zoom 14.
// Usage (voir README.md, « Régénérer les médias et les cartes ») :
//   python3 tools/cartes/tuiles.py <dossier tuiles>
//   NODE_PATH=<node_modules avec d3-geo, @mapbox/vector-tile@1, pbf@3> \
//   node tools/cartes/quartier.mjs <dossier tuiles> encre <sortie>/quartier-page.svg <sortie>/quartier-image.svg tools/cartes/quartier-reperes.json
//
// Deux sorties :
//  · « dans la page » : SVG à intégrer dans le HTML. Le fond de carte est un <svg viewBox> qui s'adapte à la largeur ;
//    les points et les étiquettes sont posés par-dessus en pourcentages, avec des tailles en pixels réels :
//    le texte garde 12–13 px que la carte fasse 335 px (mobile) ou 800 px de large.
//  · « image » : le même fond sans étiquettes, pour une vignette (<img>).
// Aucun <style> ni attribut style : uniquement des attributs de présentation (compatible CSP « style-src 'self' »).
// Les temps de marche sont calculés sur le réseau des rues et chemins (plus court chemin), à 80 m/min.

import fs from "fs";
import path from "path";
import zlib from "zlib";
import { createRequire } from "module";

const require = createRequire(path.join(process.env.NODE_PATH || ".", "/"));
const { VectorTile } = require("@mapbox/vector-tile");
const Pbf = require("pbf");
const d3 = require("d3-geo");

const [dossier, theme = "encre", sortiePage, sortieImage, sortieJson] = process.argv.slice(2);
if (!dossier || !sortiePage || !sortieImage || !sortieJson) {
  console.error("Usage : node quartier.mjs <tuiles> <clair|encre> <page.svg> <image.svg> <reperes.json>");
  process.exit(1);
}

// ---------- Réglages ----------
const L = 1000, H = 800;                       // cadre 5:4
// Pour un vrai bien : ne jamais mettre l'adresse ici. Prendre un point décalé de 50 à 100 m, au hasard,
// pour que le centre du cercle ne désigne pas l'immeuble.
const CENTRE = [6.6262, 46.5137];              // position APPROXIMATIVE du bien fictif [lon, lat]
const RAYON_M = 150;                           // rayon du cercle « zone du bien »
const M_PAR_UNITE = 1.9;                       // échelle : 1 unité = 1,9 m → 1,9 km de large
const POSITION_CENTRE = [0.5, 0.36];           // le bien dans le tiers haut, le lac en bas
const VITESSE = 80;                            // m/min, marche tranquille
// cote : où poser l'étiquette par rapport au point (e = à droite, o = à gauche, s = dessous, n = dessus)
const REPERES = [
  { num: 1, nom: "Gare de Lausanne", court: "Gare", lonlat: [6.62917, 46.51700], cote: "e" },
  { num: 2, nom: "Parc de Milan", court: "Parc", lonlat: [6.62279, 46.51431], cote: "o" },
  { num: 3, nom: "École de Montriond", court: "École", lonlat: [6.62375, 46.51604], cote: "o" },
  { num: 4, nom: "Commerces, boulevard de Grancy", court: "Commerces", lonlat: [6.62820, 46.51572], cote: "e" },
  { num: 5, nom: "Ouchy, bord du lac", court: "Lac", lonlat: [6.62700, 46.50600], cote: "o" },
];
const THEMES = {
  clair: {
    fond: "#EEEAE1", vert: "#E2E1D2", lac: "#D2DBDD", rail: "#DAD4C8", rue: "#FFFFFF",
    accent: "#926216", accentFond: 0.13, point: "#141210", halo: "#EEEAE1", texte: "#141210", temps: "#5F5A52",
    largeurs: { mineure: 2.4, moyenne: 3.6, majeure: 6 },
  },
  encre: {
    fond: "#171513", vert: "#1D1E19", lac: "#1C2427", rail: "#2C2824", rue: "#34302B", rueMajeure: "#4B453D",
    accent: "#D6AA3F", accentFond: 0.16, point: "#F4F1EA", halo: "#171513", texte: "#F4F1EA", temps: "#B8B2A7",
    largeurs: { mineure: 2, moyenne: 3, majeure: 4.6 },
  },
};
const T = THEMES[theme];
if (!T) { console.error("Thème inconnu : " + theme); process.exit(1); }
const POLICE = "Inter Tight, Arial, Helvetica, sans-serif";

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

// ---------- Projection et cadre ----------
const RAYON_TERRE = 6378137;
const echelle = (RAYON_TERRE * Math.cos((CENTRE[1] * Math.PI) / 180)) / M_PAR_UNITE;
const projection = d3.geoMercator().center(CENTRE).scale(echelle)
  .translate([L * POSITION_CENTRE[0], H * POSITION_CENTRE[1]]);
projection.clipExtent([[-6, -6], [L + 6, H + 6]]);
const trace = d3.geoPath(projection).digits(1);
const [o, n] = projection.invert([0, 0]), [e, s] = projection.invert([L, H]);
const VUE = { ouest: o, est: e, sud: s, nord: n };

// ---------- Lecture des tuiles ----------
const entites = [];
for (const f of fs.readdirSync(dossier).filter((x) => x.endsWith(".pbf"))) {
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
const versM = ([lon, lat]) => [lon * KX, lat * KY];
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

function dansVue(g) {
  const [[x0, y0], [x1, y1]] = d3.geoBounds(g);
  return !(x1 < VUE.ouest - 0.002 || x0 > VUE.est + 0.002 || y1 < VUE.sud - 0.002 || y0 > VUE.nord + 0.002);
}
const cheminDe = (liste, tol, aireMin = 0) => liste.filter(dansVue)
  .filter((x) => !aireMin || trace.area(x.geometry) >= aireMin)
  .map((x) => trace(simplifieGeom(x.geometry, tol)) || "").join("");

// ---------- Ce que la carte montre (et ce qu'elle cache) ----------
// Montré : le lac, les grands espaces verts, les rues en trois largeurs, le faisceau ferroviaire en une seule bande.
// Caché : bâtiments, commerces, icônes, noms de rues, chemins piétons, petites pelouses.
const p = (x) => x.properties;
const lacs = entites.filter((x) => x.couche === "water" && ["lake", "river", "pond"].includes(p(x).class));
const verts = entites.filter((x) =>
  (x.couche === "landcover" && p(x).class === "grass" && ["park", "garden", "recreation_ground", "grass", "meadow"].includes(p(x).subclass)) ||
  (x.couche === "landcover" && p(x).class === "wood") ||
  (x.couche === "landuse" && ["cemetery", "pitch"].includes(p(x).class)) ||
  (x.couche === "park"));
const estTunnel = (x) => p(x).brunnel === "tunnel";
const rues = (classes) => entites.filter((x) => x.couche === "transportation" && classes.includes(p(x).class) && !estTunnel(x));
const ruesMajeures = rues(["motorway", "trunk", "primary", "secondary"]);
const ruesMoyennes = rues(["tertiary"]);
const ruesMineures = rues(["minor"]);
const rails = entites.filter((x) => x.couche === "transportation" && p(x).class === "rail" && !estTunnel(x) && !p(x).service);

// ---------- Réseau piéton et temps de marche ----------
const PAS = 8, LIEN = 6, marge = 0.004;
const noeuds = [], voisins = [], grille = new Map();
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
const marchables = entites.filter((x) => x.couche === "transportation" &&
  !["rail", "transit", "ferry", "motorway", "pier", "aerialway"].includes(p(x).class) && p(x).subclass !== "platform");
for (const x of marchables) {
  const g = x.geometry;
  const lignes = g.type === "LineString" ? [g.coordinates] : g.type === "MultiLineString" ? g.coordinates : [];
  for (const ligne of lignes) {
    let prec = null;
    for (let j = 0; j < ligne.length; j++) {
      const [lon, lat] = ligne[j];
      if (lon < VUE.ouest - marge || lon > VUE.est + marge || lat < VUE.sud - marge || lat > VUE.nord + marge) { prec = null; continue; }
      const [mx, my] = versM(ligne[j]);
      if (prec) {
        const [px, py] = noeuds[prec.i];
        const d = Math.hypot(mx - px, my - py), k = Math.max(1, Math.ceil(d / PAS));
        let a = prec.i;
        for (let q = 1; q <= k; q++) {
          const b = ajouteNoeud(px + ((mx - px) * q) / k, py + ((my - py) * q) / k);
          relie(a, b, d / k); a = b;
        }
        prec = { i: a };
      } else prec = { i: ajouteNoeud(mx, my) };
    }
  }
}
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
  const [k, ecart] = plusProche(r.lonlat);
  const metres = distances[k] + ecart + ecartDepart;
  const [cx, cy] = versM(CENTRE), [rx, ry] = versM(r.lonlat);
  return { num: r.num, nom: r.nom, court: r.court, lonlat: r.lonlat, metres: Math.round(metres),
    vol: Math.round(Math.hypot(rx - cx, ry - cy)), minutes: Math.max(1, Math.round(metres / VITESSE)), cote: r.cote };
});

// ---------- SVG ----------
const [cx, cy] = projection(CENTRE);
const rayon = RAYON_M / M_PAR_UNITE;
const fondDeCarte = (avecPoints) => {
  const rueMaj = T.rueMajeure || T.rue;
  const lw = T.largeurs;
  const traitRue = (couleur, largeur, d) => d ? `<path fill="none" stroke="${couleur}" stroke-width="${largeur}" stroke-linecap="round" stroke-linejoin="round" d="${d}"/>` : "";
  let s = `<rect width="${L}" height="${H}" fill="${T.fond}"/>`;
  s += `<path fill="${T.vert}" d="${cheminDe(verts, 3, 700)}"/>`;
  s += `<path fill="${T.lac}" d="${cheminDe(lacs, 2.5)}"/>`;
  s += traitRue(T.rail, 3, cheminDe(rails, 3));
  s += traitRue(T.rue, lw.mineure, cheminDe(ruesMineures, 2));
  s += traitRue(T.rue, lw.moyenne, cheminDe(ruesMoyennes, 2));
  s += traitRue(rueMaj, lw.majeure, cheminDe(ruesMajeures, 2));
  // Le seul élément dans la couleur principale : la zone du bien (jamais l'adresse exacte).
  s += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rayon.toFixed(1)}" fill="${T.accent}" fill-opacity="${T.accentFond}" stroke="${T.accent}" stroke-width="2" vector-effect="non-scaling-stroke"/>`;
  if (avecPoints) {
    s += resultats.map((r) => {
      const [x, y] = projection(r.lonlat);
      return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="7" fill="${T.point}" stroke="${T.halo}" stroke-width="3"/>`;
    }).join("");
  }
  return s;
};

const pct = (v, total) => ((v / total) * 100).toFixed(2) + "%";
function etiquette(xPct, yPct, cote, contenu, poids = "600") {
  const ecart = 9;
  const ancre = cote === "e" ? "start" : cote === "o" ? "end" : "middle";
  const dx = cote === "e" ? ecart : cote === "o" ? -ecart : 0;
  const dy = cote === "s" ? 18 : cote === "n" ? -10 : 4.5;
  return `<text x="${xPct}" y="${yPct}" dx="${dx}" dy="${dy}" text-anchor="${ancre}" font-weight="${poids}">${contenu}</text>`;
}
const titre = "Exemple : plan du quartier Sous-Gare à Lausanne. Un cercle indique la zone approximative du bien ; "
  + resultats.map((r) => `${r.nom} à ${r.minutes} minutes à pied`).join(", ") + ".";
let page = `<svg xmlns="http://www.w3.org/2000/svg" class="carte-quartier carte-quartier-${theme}" width="${L}" height="${H}" role="img" aria-labelledby="carte-quartier-titre">`;
page += `<title id="carte-quartier-titre">${titre}</title>`;
page += `<svg viewBox="0 0 ${L} ${H}" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${fondDeCarte(false)}</svg>`;
page += `<g class="cq-calque" aria-hidden="true" font-family="${POLICE}" font-size="13" paint-order="stroke" stroke="${T.halo}" stroke-width="4" stroke-linejoin="round">`;
for (const r of resultats) {
  const [x, y] = projection(r.lonlat);
  const xp = pct(x, L), yp = pct(y, H);
  page += `<circle cx="${xp}" cy="${yp}" r="4.5" fill="${T.point}" stroke="${T.halo}" stroke-width="2.5"/>`;
  page += etiquette(xp, yp, r.cote, `<tspan fill="${T.texte}">${r.court}</tspan><tspan fill="${T.temps}" font-weight="400"> — ${r.minutes} min</tspan>`);
}
page += etiquette(pct(cx, L), pct(cy + rayon, H), "s", `<tspan fill="${T.texte}">Zone du bien</tspan>`);
page += `</g></svg>`;

const image = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${L} ${H}" width="${L}" height="${H}">${fondDeCarte(true)}</svg>\n`;

fs.writeFileSync(sortiePage, page + "\n");
fs.writeFileSync(sortieImage, image);
fs.writeFileSync(sortieJson, JSON.stringify(resultats.map(({ cote, ...r }) => r), null, 2) + "\n");
console.log(`${theme} · page ${(page.length / 1024).toFixed(1)} Ko · image ${(image.length / 1024).toFixed(1)} Ko · ${noeuds.length} nœuds`);
for (const r of resultats) console.log(`  ${r.num}. ${r.nom} : ${r.metres} m par les rues (${r.vol} m à vol d'oiseau) → ${r.minutes} min`);
