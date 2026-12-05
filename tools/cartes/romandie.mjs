// Velora — carte de la zone d'intervention (Suisse romande), pour la page d'accueil.
//
// Données : swiss-maps (OFS ThemaKart / swisstopo), TopoJSON en WGS84.
// Usage :
//   NODE_PATH=<node_modules avec swiss-maps, d3-geo, topojson-client, topojson-simplify> \
//   node tools/cartes/romandie.mjs <node_modules>/swiss-maps/2025/ch-combined.json encre <sortie>/romandie.svg
//
// Cadrage serré sur les six cantons : le reste de la Suisse sort du cadre à droite.
// Le fond de carte est un <svg viewBox> qui s'adapte à la largeur ; les codes des cantons sont posés
// par-dessus en pourcentages, en pixels réels (lisibles à 375 px comme sur grand écran).
// Aucun <style> ni attribut style : uniquement des attributs de présentation (CSP « style-src 'self' »).
import { createRequire } from "module";
import fs from "fs";
import path from "path";
const require = createRequire(path.join(process.env.NODE_PATH || ".", "/"));
const d3 = require("d3-geo");
const topojson = require("topojson-client");
const simp = require("topojson-simplify");

const [, , entree, theme = "encre", sortie] = process.argv;
if (!entree || !sortie) { console.error("Usage : node romandie.mjs <ch-combined.json> <clair|encre> <sortie.svg>"); process.exit(1); }

const THEMES = {
  // Aplats : la Romandie dans une teinte d'or, contour or ; le reste de la Suisse en ton neutre, sans frontières internes.
  clair: { fond: "#F4F1EA", suisse: "#E4DFD4", zone: "#926216", zoneFond: 0.17, bordsZone: "#F4F1EA", lac: "#D2DBDD",
    texte: "#141210", halo: "#F4F1EA", style: "aplat" },
  // Trame de points : points or sur la Romandie, points éteints ailleurs (la zone, pas l'adresse).
  encre: { fond: "#171513", suisse: "#302C28", zone: "#D6AA3F", bordsZone: "#171513", lac: "#1C2427",
    texte: "#F4F1EA", halo: "#171513", style: "points" },
};
const T = THEMES[theme];
if (!T) { console.error("Thème inconnu : " + theme); process.exit(1); }
const POLICE = "Inter Tight, Arial, Helvetica, sans-serif";

let topo = JSON.parse(fs.readFileSync(entree, "utf8"));
topo = simp.presimplify(topo);
topo = simp.simplify(topo, simp.quantile(topo, 0.12));

const ROMANDIE = { 25: "GE", 22: "VD", 23: "VS", 10: "FR", 24: "NE", 26: "JU" };
const geoms = topo.objects.cantons.geometries;
const estR = (g) => Boolean(ROMANDIE[g.id]);

const L = 1000, H = 800;
const romandie = topojson.merge(topo, geoms.filter(estR));
// La Romandie occupe la gauche du cadre ; à droite, la Suisse continue hors champ.
const proj = d3.geoMercator().fitExtent([[36, 40], [800, H - 40]], romandie);
proj.clipExtent([[-4, -4], [L + 4, H + 4]]);
const trace = d3.geoPath(proj).digits(1);

const suisse = topojson.feature(topo, topo.objects.country);
// Frontières entre cantons romands, sans les petites enclaves (FR/VD autour du lac de Neuchâtel) : trop de bruit à cette échelle.
const meshR = topojson.mesh(topo, topo.objects.cantons, (a, b) => a !== b && estR(a) && estR(b));
const longueur = (ligne) => d3.geoPath(proj).measure({ type: "LineString", coordinates: ligne });
const bordsR = { type: "MultiLineString", coordinates: meshR.coordinates.filter((l) => {
  const ferme = l[0][0] === l[l.length - 1][0] && l[0][1] === l[l.length - 1][1];
  return !(ferme && longueur(l) < 120);
}) };
const lacs = topojson.feature(topo, topo.objects.lakes).features.filter((l) => d3.geoArea(l) > 2.5e-6);

// Position des codes : centre du canton, puis petit décalage (en pixels réels) pour éviter lacs et bords.
const DECALAGE = { GE: [-2, 24], VD: [-8, -10], VS: [8, 4], FR: [0, 8], NE: [-4, 4], JU: [2, 2] };

let carte = `<rect width="${L}" height="${H}" fill="${T.fond}"/>`;
if (T.style === "aplat") {
  carte += `<path fill="${T.suisse}" d="${trace(suisse)}"/>`;
  carte += `<path fill="${T.zone}" fill-opacity="${T.zoneFond}" d="${trace(romandie)}"/>`;
  carte += `<path fill="${T.lac}" d="${lacs.map((l) => trace(l)).join("")}"/>`;
  carte += `<path fill="none" stroke="${T.bordsZone}" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linejoin="round" d="${trace(bordsR)}"/>`;
  carte += `<path fill="none" stroke="${T.zone}" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linejoin="round" d="${trace(romandie)}"/>`;
} else {
  const PAS = 15, R = 4.2;
  carte += `<defs><pattern id="pts-suisse" width="${PAS}" height="${PAS}" patternUnits="userSpaceOnUse"><circle cx="${PAS / 2}" cy="${PAS / 2}" r="${R}" fill="${T.suisse}"/></pattern>`;
  carte += `<pattern id="pts-zone" width="${PAS}" height="${PAS}" patternUnits="userSpaceOnUse"><circle cx="${PAS / 2}" cy="${PAS / 2}" r="${R}" fill="${T.zone}"/></pattern></defs>`;
  carte += `<path fill="url(#pts-suisse)" d="${trace(suisse)}"/>`;
  carte += `<path fill="${T.fond}" d="${trace(romandie)}"/>`;
  carte += `<path fill="url(#pts-zone)" d="${trace(romandie)}"/>`;
  carte += `<path fill="${T.lac}" d="${lacs.map((l) => trace(l)).join("")}"/>`;
  carte += `<path fill="none" stroke="${T.bordsZone}" stroke-width="2.5" vector-effect="non-scaling-stroke" stroke-linejoin="round" d="${trace(bordsR)}"/>`;
}

let svg = `<svg xmlns="http://www.w3.org/2000/svg" class="carte-romandie carte-romandie-${theme}" width="${L}" height="${H}" role="img" aria-labelledby="carte-romandie-titre">`;
svg += `<title id="carte-romandie-titre">Carte de la Suisse romande. Les cantons couverts sont mis en valeur : Genève, Vaud, Valais, Fribourg, Neuchâtel et Jura.</title>`;
svg += `<svg viewBox="0 0 ${L} ${H}" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${carte}</svg>`;
svg += `<g aria-hidden="true" font-family="${POLICE}" font-size="13" font-weight="600" letter-spacing="1.3" text-anchor="middle" fill="${T.texte}" paint-order="stroke" stroke="${T.halo}" stroke-width="4" stroke-linejoin="round">`;
for (const g of geoms.filter(estR)) {
  const code = ROMANDIE[g.id];
  const [x, y] = proj(d3.geoCentroid(topojson.feature(topo, g)));
  const [dx, dy] = DECALAGE[code];
  svg += `<text x="${((x / L) * 100).toFixed(2)}%" y="${((y / H) * 100).toFixed(2)}%" dx="${dx}" dy="${dy + 4.5}">${code}</text>`;
}
svg += `</g></svg>`;
fs.writeFileSync(sortie, svg + "\n");
console.log(`${theme} · ${(svg.length / 1024).toFixed(1)} Ko`);
