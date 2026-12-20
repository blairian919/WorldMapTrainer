// Top deceased people by birthplace (Pantheon 2025, CC BY 4.0) for each country/territory and US state -> site/figures.json
import fs from 'fs';
import * as tc from 'topojson-client';
import { geoContains, geoBounds } from 'd3-geo';
import { parse } from '/tmp/csvparse.mjs';
const S = '/home/user/site';
const world = JSON.parse(fs.readFileSync(S + '/world.json')), tiny = JSON.parse(fs.readFileSync(S + '/tiny.json')), us = JSON.parse(fs.readFileSync(S + '/usmap.json'));
const C = JSON.parse(fs.readFileSync(S + '/countries.json'));
const feats = [];
const add = (f, key) => { if (!f.id) return; const b = geoBounds(f); feats.push({ f, key, b }); };
for (const f of tiny.features) if (C[f.id]) add(f, f.id);
const tinyIds = new Set(feats.map(x => x.key));
for (const f of tc.feature(world, world.objects.countries).features) if (C[f.id] && !tinyIds.has(f.id)) add(f, f.id);
const states = tc.feature(us, us.objects.states).features.map(f => ({ f, key: 's:' + f.id, b: geoBounds(f) }));
const inB = (b, x, y) => (b[0][0] <= b[1][0] ? x >= b[0][0] - .5 && x <= b[1][0] + .5 : x >= b[0][0] - .5 || x <= b[1][0] + .5) && y >= b[0][1] - .5 && y <= b[1][1] + .5;
const rows = parse(fs.readFileSync('/home/user/build/dl/pantheon/p.csv', 'utf8'));
const head = rows.shift(); const I = Object.fromEntries(head.map((h, i) => [h, i]));
const by = {};
const byName = {}; for (const c of Object.values(C)) { byName[c.name] = c.id; byName[c.official] = c.id; }
Object.assign(byName, { 'United States': 'US', 'United Kingdom': 'GB', 'Russia': 'RU', 'Czech Republic': 'CZ', 'Turkey': 'TR', 'Ivory Coast': 'CI', 'Cape Verde': 'CV', 'Democratic Republic of the Congo': 'CD', 'Republic of the Congo': 'CG', 'Macedonia': 'MK', 'North Macedonia': 'MK', 'Swaziland': 'SZ', 'East Timor': 'TL', 'Burma': 'MM', 'South Korea': 'KR', 'North Korea': 'KP', 'Vatican City': 'VA', 'Palestine': 'PS', 'Taiwan': 'TW', 'Iran': 'IR', 'Syria': 'SY', 'Laos': 'LA', 'Vietnam': 'VN', 'Bolivia': 'BO', 'Venezuela': 'VE', 'Tanzania': 'TZ', 'Moldova': 'MD', 'Micronesia': 'FM', 'Brunei': 'BN', 'Kosovo': 'XK' });
let n = 0, miss = 0;
for (const r of rows) {
  if (r[I.alive] !== 'FALSE' || r[I.is_group] === 'TRUE') continue;
  const x = +r[I.bplace_lon], y = +r[I.bplace_lat]; if (!r[I.bplace_lon] || !isFinite(x)) continue;
  n++;
  const p = { name: r[I.name], occ: r[I.occupation], b: r[I.birthyear] ? +r[I.birthyear] : null, d: r[I.deathyear] ? +r[I.deathyear] : null, wp: +r[I.wp_id] || null, hpi: +r[I.hpi], place: r[I.bplace_name] };
  let hit = null;
  for (const F of feats) if (inB(F.b, x, y) && geoContains(F.f, [x, y])) { hit = F.key; break; }
  if (!hit) hit = byName[r[I.bplace_country]] || null;
  if (!hit) { miss++; continue; }
  (by[hit] ||= []).push(p);
  if (hit === 'US') for (const F of states) if (inB(F.b, x, y) && geoContains(F.f, [x, y])) { (by[F.key] ||= []).push(p); break; }
}
const out = {};
for (const [k, L] of Object.entries(by)) out[k] = L.sort((a, b) => b.hpi - a.hpi).slice(0, 6).map(({ hpi, ...p }) => p);
fs.writeFileSync(S + '/figures.json', JSON.stringify(out));
console.log('people', n, 'unmatched', miss, 'places', Object.keys(out).length);
for (const k of ['US', 'FR', 'GB', 'CN', 'IN', 'GI', 'XK', 'TA', 's:CA', 's:WY', 'PR', 'AE', 'NU']) console.log(k, (out[k] || []).map(p => `${p.name} (${p.occ}, ${p.b}–${p.d})`).join('; '));
