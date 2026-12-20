import fs from 'fs';
import * as tc from 'topojson-client';
import { geoCentroid, geoContains, geoDistance } from 'd3-geo';
const SITE = process.argv[2];
const C = JSON.parse(fs.readFileSync(`${SITE}/countries.json`));
const world = JSON.parse(fs.readFileSync(`${SITE}/world.json`));
const wt = JSON.parse(fs.readFileSync(`${SITE}/water.json`));
const cf = tc.feature(world, world.objects.countries).features;
const wf = tc.feature(wt, wt.objects.water).features;
const fix = { 'Caspian Sea': 'Asia' };
const out = {};
for (const f of wf) {
  const t = f.properties.type; if (t !== 'Lakes' && t !== 'Rivers') continue;
  const p = geoCentroid(f);
  let hit = cf.find(c => geoContains(c, p));
  if (!hit) hit = cf.reduce((b, c) => { const d = geoDistance(p, geoCentroid(c)); return !b || d < b.d ? { c, d } : b; }, null).c;
  let reg = C[hit.id]?.region;
  if (hit.id === 'RU' && p[0] > 60) reg = 'Asia';
  if (hit.id === 'TR') reg = 'Asia';
  out[f.id] = reg; 
}
for (const g of wt.objects.water.geometries) if (out[g.id]) g.properties.cont = out[g.id];
fs.writeFileSync(`${SITE}/water.json`, JSON.stringify(wt));
const by = {}; for (const [id, r] of Object.entries(out)) (by[r] ||= []).push(id);
for (const [r, ids] of Object.entries(by)) console.log(r, ids.length, ids.join(' '));
