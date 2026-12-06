// Génère la carte SVG de la Suisse romande (fragment à insérer dans index.html).
// Données : swiss-maps (OFS ThemaKart / swisstopo), TopoJSON en WGS84.
// Usage : NODE_PATH=<node_modules> node tools/cartes/romandie.mjs <ch-combined.json> <sortie.svg>
// Dépendances : swiss-maps@4.7.0 d3-geo topojson-client topojson-simplify
import { createRequire } from "module";
import fs from "fs";
const require = createRequire(process.env.NODE_PATH + "/");
const d3 = require("d3-geo");
const topojson = require("topojson-client");
const simp = require("topojson-simplify");

const [, , input, output] = process.argv;
let topo = JSON.parse(fs.readFileSync(input, "utf8"));
topo = simp.presimplify(topo);
topo = simp.simplify(topo, simp.quantile(topo, 0.06));

const ROMANDIE = { 25: "GE", 22: "VD", 23: "VS", 10: "FR", 24: "NE", 26: "JU" };
const geoms = topo.objects.cantons.geometries;
const isR = (g) => Boolean(ROMANDIE[g.id]);

const country = topojson.feature(topo, topo.objects.country);
const W = 800, H = 520;
const proj = d3.geoMercator().fitExtent([[16, 16], [W - 16, H - 16]], country);
const path = d3.geoPath(proj).digits(1);

const romandie = topojson.merge(topo, geoms.filter(isR));
const autres = topojson.merge(topo, geoms.filter((g) => !isR(g)));
const bordsR = topojson.mesh(topo, topo.objects.cantons, (a, b) => a !== b && isR(a) && isR(b));
const bordsAutres = topojson.mesh(topo, topo.objects.cantons, (a, b) => a !== b && !isR(a) && !isR(b));
const lacs = topojson.feature(topo, topo.objects.lakes).features.filter((l) => d3.geoArea(l) > 4e-7);

// Genève est trop petit pour porter son nom : étiquette posée dessous, sur le sable, donc en mocha (classe c-etiquette-dehors).
const lbl = { GE: [0, 45], VD: [-6, -12], VS: [10, 6], FR: [0, 4], NE: [-4, 2], JU: [0, 0] };
let out = `<svg class="carte-romandie" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="carte-romandie-titre">`;
out += `<title id="carte-romandie-titre">Carte de la Suisse. Les cantons de Genève, Vaud, Valais, Fribourg, Neuchâtel et du Jura sont mis en valeur.</title>`;
out += `<path class="c-autres" d="${path(autres)}"/>`;
out += `<path class="c-bord-autres" d="${path(bordsAutres)}"/>`;
out += `<path class="c-romandie" d="${path(romandie)}"/>`;
out += `<path class="c-lacs" d="${lacs.map((l) => path(l)).join("")}"/>`;
out += `<path class="c-bord-romandie" d="${path(bordsR)}"/>`;
out += `<g class="c-etiquettes">`;
for (const g of geoms.filter(isR)) {
  const code = ROMANDIE[g.id];
  const [x, y] = proj(d3.geoCentroid(topojson.feature(topo, g)));
  const [dx, dy] = lbl[code];
  const classe = code === "GE" ? ' class="c-etiquette-dehors"' : "";
  out += `<text${classe} x="${(x + dx).toFixed(0)}" y="${(y + dy).toFixed(0)}">${code}</text>`;
}
out += `</g></svg>`;
fs.writeFileSync(output, out + "\n");
console.log("ok", (out.length / 1024).toFixed(1), "Ko");
