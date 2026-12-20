// Builds data files for the geography site from downloaded sources.
import fs from 'fs';
import * as tc from 'topojson-client';
import * as ts from 'topojson-server';
import * as tsimp from 'topojson-simplify';
import { geoCentroid, geoArea, geoBounds } from 'd3-geo';
import pc from 'polygon-clipping';

const DL = process.argv[2], OUT = process.argv[3];
const J = p => JSON.parse(fs.readFileSync(`${DL}/${p}`, 'utf8'));

const iso = J('pyc/pycountry/databases/iso3166-1.json')['3166-1'];
const iso2 = J('pyc/pycountry/databases/iso3166-2.json')['3166-2'];
const rc = Object.fromEntries(J('rc.json').map(c => [c.cca2, c]));
const numTo2 = Object.fromEntries(iso.map(c => [c.numeric, c.alpha_2]));

// ---------- subdivisions (top level only) ----------
const subs = {};
for (const s of iso2) {
  if (s.parent) continue;
  const cc = s.code.slice(0, 2);
  (subs[cc] ||= {}); subs[cc][s.type] = (subs[cc][s.type] || 0) + 1;
}

// ---------- regions ----------
function regionOf(c) {
  if (c.region === 'Americas') return c.subregion === 'South America' ? 'South America' : 'North America';
  if (c.region === 'Antarctic') return 'Antarctica';
  return c.region; // Africa, Asia, Europe, Oceania
}

// ---------- country records ----------
const countries = {};
for (const c of iso) {
  const r = rc[c.alpha_2];
  const sd = subs[c.alpha_2] || {};
  const types = Object.entries(sd).sort((a, b) => b[1] - a[1]);
  countries[c.alpha_2] = {
    id: c.alpha_2, a3: c.alpha_3, num: c.numeric,
    name: c.common_name || r.name.common || c.name,
    official: r.name.official,
    region: regionOf(r), subregion: r.subregion || '',
    capital: r.capital || [], population: r.population, area: r.area,
    languages: Object.values(r.languages || {}),
    currencies: Object.values(r.currencies || {}).map(x => x.name + (x.symbol ? ` (${x.symbol})` : '')),
    demonym: r.demonyms?.eng?.m || '',
    landlocked: r.landlocked, borders: r.borders || [],
    independent: r.independent, un: r.unMember,
    drive: r.car?.side || '', tld: (r.tld || [])[0] || '',
    latlng: r.latlng, timezones: (r.timezones || []).length,
    subdiv: { total: Object.values(sd).reduce((a, b) => a + b, 0), types },
  };
}
// prettier names where ISO short names are clunky
const nice = { CV: 'Cabo Verde', MO: 'Macao', BO: 'Bolivia', VE: 'Venezuela', IR: 'Iran', KR: 'South Korea', KP: 'North Korea', LA: 'Laos', MD: 'Moldova', RU: 'Russia', SY: 'Syria', TZ: 'Tanzania', VN: 'Vietnam', FM: 'Micronesia', BN: 'Brunei', CD: 'DR Congo', CG: 'Republic of the Congo', PS: 'Palestine', TW: 'Taiwan', MK: 'North Macedonia', CZ: 'Czechia', TR: 'Türkiye', VA: 'Vatican City', SZ: 'Eswatini', CI: "Côte d'Ivoire", GB: 'United Kingdom', US: 'United States', FK: 'Falkland Islands', MF: 'Saint Martin', SX: 'Sint Maarten', BQ: 'Caribbean Netherlands', SH: 'Saint Helena, Ascension and Tristan da Cunha', UM: 'U.S. Minor Outlying Islands', VG: 'British Virgin Islands', VI: 'U.S. Virgin Islands', HM: 'Heard and McDonald Islands', KN: 'Saint Kitts and Nevis', VC: 'Saint Vincent and the Grenadines', BL: 'Saint Barthélemy', PM: 'Saint Pierre and Miquelon' };
for (const [k, v] of Object.entries(nice)) countries[k].name = v;

// ---------- Unicode CLDR regions beyond ISO 3166-1 ----------
// CLDR (used by phones and browsers) adds Kosovo and gives some island groups and enclaves their own codes.
{
  const x = rc.XK;
  countries.XK = {
    id: 'XK', a3: 'XKX', num: '', name: 'Kosovo', official: x.name.official, region: 'Europe', subregion: x.subregion || 'Southeast Europe',
    capital: x.capital || ['Pristina'], population: x.population, area: x.area,
    languages: Object.values(x.languages || {}), currencies: Object.values(x.currencies || {}).map(c => c.name + (c.symbol ? ` (${c.symbol})` : '')),
    demonym: x.demonyms?.eng?.m || 'Kosovar', landlocked: true, borders: x.borders || [], independent: true, un: false,
    drive: x.car?.side || 'right', tld: '', latlng: x.latlng, timezones: 1, subdiv: { total: 0, types: [] },
    cldr: true, status: 'Independent since 2008, recognized by about half of UN members (not Serbia)',
  };
  const part = (from, id, o) => (countries[id] = { ...countries[from], id, a3: '', num: '', borders: [], subdiv: { total: 0, types: [] }, cldr: true, ...o });
  const shPart = 'Part of the British overseas territory of Saint Helena, Ascension and Tristan da Cunha';
  Object.assign(countries.SH, { name: 'Saint Helena', capital: ['Jamestown'], population: 3980, area: 121.8, currencies: ['Saint Helena pound (£)', 'Pound sterling (£)'], status: shPart, subdiv: { total: 0, types: [] } });
  part('SH', 'AC', { name: 'Ascension Island', official: 'Ascension Island', capital: ['Georgetown'], population: 806, area: 88, currencies: ['Saint Helena pound (£)'], demonym: '', tld: '.ac', latlng: [-7.95, -14.36], status: shPart });
  part('SH', 'TA', { name: 'Tristan da Cunha', official: 'Tristan da Cunha', capital: ['Edinburgh of the Seven Seas'], population: 221, area: 207, currencies: ['Pound sterling (£)'], demonym: 'Tristanian', tld: '', latlng: [-37.11, -12.28], status: shPart });
  part('ES', 'IC', { name: 'Canary Islands', official: 'Canary Islands', region: 'Africa', subregion: 'Northern Africa', capital: ['Santa Cruz de Tenerife', 'Las Palmas de Gran Canaria'], population: 2279631, area: 7446, landlocked: false, independent: false, un: false, tld: '', latlng: [28.3, -15.6], status: 'Autonomous community of Spain' });
  part('ES', 'EA', { name: 'Ceuta and Melilla', official: 'Autonomous Cities of Ceuta and Melilla', region: 'Africa', subregion: 'Northern Africa', capital: [], population: 83567 + 87067, area: 34.1, landlocked: false, independent: false, un: false, tld: '', latlng: [35.6, -4.1], borders: ['MAR'], status: 'Two autonomous cities of Spain on the coast of Morocco' });
  part('IO', 'DG', { name: 'Diego Garcia', official: 'Diego Garcia', capital: [], population: 2000, area: 30, currencies: ['United States dollar ($)'], tld: '', latlng: [-7.31, 72.41], status: 'Part of the British Indian Ocean Territory; a military base with no permanent residents' });
  // US Minor Outlying Islands: split into the nine islands, using their ISO 3166-2 codes
  const um = (id, name, region, subregion, area, pop, latlng, status) => part('UM', id, { name, official: name, region, subregion, capital: [], area, population: pop, latlng, tld: '', demonym: '', timezones: 1, status, cldr: false, sub: true });
  const noOne = 'Uninhabited US territory (a wildlife refuge)';
  um('UM-67', 'Johnston Atoll', 'Oceania', 'Polynesia', 2.67, 0, [16.73, -169.53], 'US territory with no permanent residents');
  um('UM-71', 'Midway Atoll', 'Oceania', 'Polynesia', 6.2, 40, [28.21, -177.37], 'US territory; about 40 refuge staff, no permanent residents');
  um('UM-76', 'Navassa Island', 'North America', 'Caribbean', 5.4, 0, [18.41, -75.02], 'Uninhabited US territory, also claimed by Haiti');
  um('UM-79', 'Wake Island', 'Oceania', 'Micronesia', 7.38, 100, [19.29, 166.64], 'US territory; about 100 military and contract workers, no permanent residents');
  um('UM-81', 'Baker Island', 'Oceania', 'Polynesia', 2.1, 0, [0.19, -176.48], noOne);
  um('UM-84', 'Howland Island', 'Oceania', 'Polynesia', 2.6, 0, [0.81, -176.62], noOne);
  um('UM-86', 'Jarvis Island', 'Oceania', 'Polynesia', 4.5, 0, [-0.37, -160.02], noOne);
  um('UM-89', 'Kingman Reef', 'Oceania', 'Polynesia', 0.03, 0, [6.4, -162.4], noOne);
  um('UM-95', 'Palmyra Atoll', 'Oceania', 'Polynesia', 11.9, 20, [5.88, -162.08], 'US territory; up to 20 staff and scientists, no permanent residents');
  delete countries.UM;
  part('FR', 'CP', { name: 'Clipperton Island', official: 'Clipperton Island', region: 'North America', subregion: 'Central America', capital: [], population: 0, area: 8.9, languages: ['French'], currencies: ['Euro (€)'], demonym: '', landlocked: false, independent: false, un: false, tld: '', latlng: [10.3, -109.22], timezones: 1, status: 'Uninhabited overseas possession of France' });
}

// ---------- country shapes ----------
const world = J('x_world-atlas-2.0.2/package/countries-50m.json');
let feats = tc.feature(world, world.objects.countries).features;
const out = [];
const pip = (poly, test) => { const c = geoCentroid({ type: 'Polygon', coordinates: poly }); return test(c[0], c[1]); };
function split(f, rules) { // rules: [[code, test]], leftovers stay with f.id
  const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
  const bins = {};
  for (const p of polys) {
    const hit = rules.find(([, t]) => pip(p, t));
    const k = hit ? hit[0] : f.id; (bins[k] ||= []).push(p);
  }
  return Object.entries(bins).map(([id, ps]) => ({ type: 'Feature', id, geometry: { type: 'MultiPolygon', coordinates: ps } }));
}
const rules = {
  FR: [['GF', (x, y) => x < -40 && x > -60 && y < 10], ['GP', (x, y) => x > -62 && x < -60.8 && y > 15.8 && y < 16.6], ['MQ', (x, y) => x > -61.3 && x < -60.7 && y > 14.3 && y < 15], ['RE', (x, y) => x > 54 && x < 57 && y < -20], ['YT', (x, y) => x > 44.8 && x < 45.5 && y < -12.5 && y > -13.2]],
  NO: [['SJ', (x, y) => y > 73]],
  NL: [['BQ', (x, y) => x < -60]],
  SH: [['AC', (x, y) => y > -10], ['TA', (x, y) => y < -30]],
  ES: [['IC', (x, y) => x < -12 && y < 30], ['EA', (x, y) => y > 35 && y < 36 && x > -5.5 && x < -2.8]],
  IO: [['DG', (x, y) => y < -7]],
  UM: [['UM-79', x => x > 0], ['UM-76', x => x > -80 && x < 0], ['UM-71', (x, y) => y > 27], ['UM-67', (x, y) => y > 15 && y < 18],
       ['UM-86', (x, y) => x > -161 && x < -159], ['UM-81', (x, y) => x < -170 && y < 0.5], ['UM-84', (x, y) => x < -170 && y >= 0.5 && y < 2],
       ['UM-89', (x, y) => y > 6.2 && y < 7], ['UM-95', (x, y) => y > 5.5 && y <= 6.2]],
  // UN / internationally recognised borders: Crimea is part of Ukraine (UN GA resolution 68/262)
  RU: [['UA', (x, y) => x > 32 && x < 37 && y > 44 && y < 46.5]],
};
for (const f of feats) {
  if (f.id == null) {
    if (f.properties.name === 'Indian Ocean Ter.') {
      for (const g of split({ ...f, id: 'X' }, [['CX', (x) => x > 100], ['CC', (x) => x < 100]])) out.push(g);
    }
    // Not ISO 3166-1 entries: ISO counts Somaliland as part of Somalia and Northern Cyprus as part of Cyprus.
    // Kosovo and the Siachen Glacier stay as plain land so the map has no holes.
    const m = { 'Somaliland': 'SO', 'N. Cyprus': 'CY', 'Kosovo': 'XK', 'Siachen Glacier': 'X-SIACHEN' }[f.properties.name];
    if (m) out.push({ type: 'Feature', id: m, geometry: f.geometry });
    continue;
  }
  const a2 = numTo2[f.id]; if (!a2) continue;
  f.id = a2; delete f.properties;
  if (rules[a2]) out.push(...split(f, rules[a2])); else out.push(f);
}
{ // Golan Heights: part of Syria under UN Security Council resolution 497 (Natural Earth shows it with Israel)
  const disp = J('ne_disp/ne_50m_admin_0_breakaway_disputed_areas.geojson').features.find(f => f.properties.NAME === 'Golan Heights');
  const coords = g => g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  const IL = out.find(f => f.id === 'IL'), SY = out.find(f => f.id === 'SY');
  const d3wind = mp => mp.map(p => p.map(r => r.slice().reverse())); // polygon-clipping winds rings the opposite way to d3
  const toPC = mp => d3wind(mp);
  const move = (area, from, to) => {
    const A = out.find(f => f.id === from), B = out.find(f => f.id === to);
    const [[x0, y0], [x1, y1]] = geoBounds(area);
    const rest = d3wind(pc.difference(toPC(coords(A.geometry)), toPC(coords(area.geometry))));
    // leftovers inside the area (slivers where the two datasets' lines differ) go with it
    const stray = p => { const c = geoCentroid({ type: 'Polygon', coordinates: p }); return geoArea({ type: 'Polygon', coordinates: p }) * 6371 ** 2 < 400 && c[0] > x0 - 0.1 && c[0] < x1 + 0.1 && c[1] > y0 - 0.1 && c[1] < y1 + 0.1; };
    A.geometry = { type: 'MultiPolygon', coordinates: rest.filter(p => !stray(p)) };
    B.geometry = { type: 'MultiPolygon', coordinates: d3wind(pc.union(toPC(coords(B.geometry)), toPC(coords(area.geometry)), ...rest.filter(stray).map(p => toPC([p])))) };
  };
  move(disp, 'IL', 'SY');
  // Western Sahara: ISO and the UN list the whole territory separately; Natural Earth draws the Moroccan-run part inside Morocco
  move(J('ne_disp/ne_50m_admin_0_breakaway_disputed_areas.geojson').features.find(f => f.properties.NOTE_BRK === 'Admin. by Morocco; Claimed by Western Sahara'), 'MA', 'EH');
}
const have = new Set(out.map(f => f.id));
console.log('no shape:', Object.keys(countries).filter(k => !have.has(k)).join(' '));
// tiny places: take 10m shapes, keep them unsimplified in their own file
const w10 = J('x_world-atlas-2.0.2/package/countries-10m.json');
const tinyIds = new Set(Object.values(countries).filter(c => c.area < 2600).map(c => c.id));
const tiny = [];
for (const f of tc.feature(w10, w10.objects.countries).features) {
  const a2 = f.id == null ? { 'Clipperton I.': 'CP' }[f.properties.name] : numTo2[f.id]; if (!a2) continue;
  const parts = rules[a2] ? split({ ...f, id: a2 }, rules[a2]) : [{ type: 'Feature', id: a2, geometry: f.geometry }];
  for (const p of parts) if (tinyIds.has(p.id)) tiny.push(p);
}
for (const f of tiny) { // fix rings wound the wrong way (they would cover the globe)
  const g = f.geometry; const polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  const fixed = polys.map(p => geoArea({ type: 'Polygon', coordinates: p }) > 2 * Math.PI ? p.map(r => r.slice().reverse()) : p);
  f.geometry = { type: 'MultiPolygon', coordinates: fixed };
}
const tinyHave = new Set(tiny.map(f => f.id));
for (let i = out.length - 1; i >= 0; i--) if (tinyHave.has(out[i].id)) out.splice(i, 1);
const r4 = g => JSON.parse(JSON.stringify(g, (k, v) => typeof v === 'number' ? Math.round(v * 1e4) / 1e4 : v));
const tinyOut = tiny.map(f => {
  const polys = r4(f.geometry.coordinates).filter(p => p[0].length > 3 && geoArea({ type: 'Polygon', coordinates: p }) < 2 * Math.PI);
  return { type: 'Feature', id: f.id, properties: {}, geometry: { type: 'MultiPolygon', coordinates: polys } };
});
fs.writeFileSync(`${OUT}/tiny.json`, JSON.stringify({ type: 'FeatureCollection', features: tinyOut }));
for (const f of tiny) out.push({ ...f, id: f.id, _tiny: 1 });
console.log('tiny from 10m:', tiny.length, [...tinyIds].filter(x => !tinyHave.has(x)).join(' '));
const mainOut = out.filter(f => !f._tiny);
let topo = ts.topology({ countries: { type: 'FeatureCollection', features: mainOut } }, 1e5);
topo = tsimp.presimplify(topo);
topo = tc.quantize(tsimp.simplify(topo, tsimp.quantile(topo, 0.5)), 1e5);
{ // merge geometries that share an id (Somalia + Somaliland, Cyprus + Northern Cyprus)
  const gs = topo.objects.countries.geometries, by = {};
  for (const g of gs) (by[g.id] ||= []).push(g);
  topo.objects.countries.geometries = Object.entries(by).map(([id, list]) => list.length === 1 ? list[0] : { ...tc.mergeArcs(topo, list), id });
}
fs.writeFileSync(`${OUT}/world.json`, JSON.stringify(topo));

// small / missing ones get a clickable dot
for (const c of Object.values(countries)) {
  c.dot = !have.has(c.id) || c.area < 2600;
  c.latlng = c.latlng.map(v => +v.toFixed(2));
}

// ---------- water ----------
const r2 = g => JSON.parse(JSON.stringify(g, (k, v) => typeof v === 'number' ? Math.round(v * 100) / 100 : v));
const water = [];
const title = s => s.toLowerCase().replace(/\b\w/g, m => m.toUpperCase());
const marine = J('ne_50m_geography_marine_polys.geojson').features;
for (const f of marine) {
  const p = f.properties; if (p.scalerank > 2 && !['sea'].includes(p.featurecla)) continue;
  if (p.scalerank > 3) continue;
  let name = p.featurecla === 'ocean' ? title(p.name) : (p.name_en || title(p.name));
  if (/ocean/i.test(name)) name = title(name);
  const type = p.featurecla === 'ocean' ? 'Oceans' : 'Seas, gulfs and bays';
  water.push({ name, type, geometry: f.geometry });
}
const lakeNames = { 'Lake Superior': 0, 'Lake Michigan': 0, 'Lake Huron': 0, 'Lake Erie': 0, 'Lake Ontario': 0, 'Lake Baikal': 0, 'Lake Victoria': 0, 'Lake Tanganyika': 0, 'Lake Malawi': 0, 'Great Bear Lake': 0, 'Great Slave Lake': 0, 'Lake Winnipeg': 0, 'Lake Ladoga': 0, 'Lake Onega': 0, 'Lake Balkhash': 0, 'Lago Titicaca': 'Lake Titicaca', 'Lago de Nicaragua': 'Lake Nicaragua', 'Lake Chad': 0, 'Lake Turkana': 0, 'Lake Volta': 0, 'Issyk-Kul': 0, 'Vänern': 'Lake Vänern', 'Lake Athabasca': 0, 'Reindeer Lake': 0, 'Dead Sea': 0, 'Great Salt Lake': 0, 'Lake Kariba': 0, 'Lake Albert': 0, 'Lake Kivu': 0, 'Lake Tana': 0, 'Lake Urmia': 0, 'Lake Van': 0, 'Lake Geneva': 0, 'Lake Balaton': 0, 'Poyang Hu': 'Poyang Lake', 'Qinghai Hu': 'Qinghai Lake', 'Tonlé Sap': 0, 'Lake Eyre North': 'Lake Eyre', 'Lake Taupo': 0, 'Lake Peipus': 0, 'Lake Nasser': 0, 'North Aral Sea': 'Aral Sea', 'South Aral Sea': 'Aral Sea', 'Lake of the Woods': 0, 'Lake Nipigon': 0, 'Lake Okeechobee': 0, 'Lake Mead': 0, 'Bodensee': 'Lake Constance', 'Lago de Chapala': 'Lake Chapala', 'Lake Edward': 0, 'Lake Kyoga': 0, 'Lake Sevan': 0, 'Sea of Galilee': 0, 'Lake Champlain': 0, 'Lake Mweru': 0, 'Lac Moeru': 'Lake Mweru', 'Lake Rukwa': 0 };
const lakes = {};
for (const f of J('ne_50m_lakes.geojson').features) {
  const n = f.properties.name; if (!(n in lakeNames)) continue;
  const name = lakeNames[n] || n;
  const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
  (lakes[name] ||= []).push(...polys);
}
for (const [name, ps] of Object.entries(lakes)) water.push({ name, type: 'Lakes', geometry: { type: 'MultiPolygon', coordinates: ps } });
// rivers: canonical name <- dataset names
const rivers = { Nile: ['Nile', 'El Bahr el Abyad', 'Bahr el Jebel', 'Albert Nile', 'Victoria Nile', 'Rosetta Branch', 'Damietta Branch'], 'Blue Nile': ['El Bahr el Azraq', 'Abay'], Amazon: ['Amazonas', 'Marañón', 'Ucayali'], Yangtze: ['Yangtze', 'Chang Jiang', 'Jinsha', 'Tongtian', 'Tuotuo'], Mississippi: ['Mississippi'], Missouri: ['Missouri', 'Madison'], Yenisey: ['Yenisey', 'Verkhniy Yenisey', 'Malyy Yenisey', 'Kyzyl-Khem'], 'Yellow River': ['Huang'], Ob: ['Ob'], Irtysh: ['Irtysh', 'Ertis', 'Ertix'], Paraná: ['Paraná'], Congo: ['Congo', 'Lualaba'], Amur: ['Amur', 'Heilong Jiang', 'Argun’'], Lena: ['Lena'], Mekong: ['Mekong', 'Lancang'], Mackenzie: ['Mackenzie', 'Slave', 'Peace'], Niger: ['Niger'], Murray: ['Murray'], Darling: ['Darling', 'Barwon'], Volga: ['Volga'], Danube: ['Danube', 'Donau', 'Bratul Chillia', 'Bratul Sulina', 'Bratul Sfintu Gheorghe', 'Borcea'], Ganges: ['Ganges'], Indus: ['Indus'], Brahmaputra: ['Brahmaputra', 'Dihang', 'Yarlung', 'Maquan'], Euphrates: ['Euphrates', 'Al Furat', 'Firat'], Tigris: ['Tigris', 'Dicle'], Rhine: ['Rhine', 'Rhein', 'Rhin', 'Nederrijn', 'Waal', 'Lek'], 'St. Lawrence': ['St. Lawrence'], Colorado: ['Colorado'], 'Rio Grande': ['Rio Grande'], Zambezi: ['Zambezi'], Orinoco: ['Orinoco'], Yukon: ['Yukon'], Columbia: ['Columbia'], Irrawaddy: ['Ayeyarwady', 'Irrawaddy Delta', 'Nmai'], Ural: ['Ural'], Dnieper: ['Dnipro', 'Dnepre'], Don: ['Don'], Orange: ['Orange'], Limpopo: ['Limpopo'], 'São Francisco': ['São  Francisco'], Tocantins: ['Tocantins'], Madeira: ['Madeira', 'Mamoré'], Ohio: ['Ohio'], Elbe: ['Elbe'], Loire: ['Loire'], Thames: ['Thames'], Seine: ['Seine'], Vistula: ['Vistula'], Kolyma: ['Kolyma'], 'Amu Darya': ['Amu  Darya', 'Panj'], 'Syr Darya': ['Syr Darya', 'Naryn'], Salween: ['Salween', 'Nu'], Xingu: ['Xingu'], Uruguay: ['Uruguay'], Senegal: ['Sénégal', 'Bafing'], 'Rio Negro': ['Negro'], Nelson: ['Nelson', 'Saskatchewan'], Tisza: ['Tisza', 'Tisa'], Po: ['Po'], Rhône: ['Rhône'], Oder: ['Oder'], Magdalena: ['Magdalena'], Okavango: ['Okavango', 'Cubango'], Ubangi: ['Ubangi', 'Uele'], 'Pearl River (Xi)': ['Xi'], Indigirka: ['Indigirka'], Angara: ['Angara'], Godavari: ['Godävari'], Hudson: ['Hudson'], Fraser: ['Fraser'] };
const rv = J('ne_50m_rivers_lake_centerlines.geojson').features;
for (const [name, alts] of Object.entries(rivers)) {
  const lines = [];
  for (const f of rv) if (alts.includes(f.properties.name) && f.geometry) {
    if (name === 'Colorado' && f.geometry.coordinates.flat(2)[0] > -80) continue; // skip Texas/Argentina Colorados
    if (name === 'Rio Negro' && f.geometry.coordinates.flat(2)[0] > -50) continue;
    if (f.geometry.type === 'LineString') lines.push(f.geometry.coordinates); else lines.push(...f.geometry.coordinates);
  }
  if (!lines.length) { console.log('no river', name); continue; }
  water.push({ name, type: 'Rivers', geometry: { type: 'MultiLineString', coordinates: lines } });
}
// dedupe names and assign ids
const seen = new Set(); const wout = [];
for (const w of water) { const id = w.name.toLowerCase().replace(/[^a-z0-9]+/g, '-'); if (seen.has(id)) continue; seen.add(id); wout.push({ type: 'Feature', id, properties: { name: w.name, type: w.type }, geometry: r2(w.geometry) }); }
let wt = ts.topology({ water: { type: 'FeatureCollection', features: wout } }, 1e5);
wt = tsimp.presimplify(wt); wt = tc.quantize(tsimp.simplify(wt, tsimp.quantile(wt, 0.3)), 1e5);
fs.writeFileSync(`${OUT}/water.json`, JSON.stringify(wt));
console.log('water', Object.entries(wout.reduce((a, f) => (a[f.properties.type] = (a[f.properties.type] || 0) + 1, a), {})));

// ---------- flags ----------
const flags = {};
for (const k of Object.keys(countries)) {
  const p = `${DL}/x_flag-icons-7.9.0/package/flags/4x3/${k.toLowerCase()}.svg`;
  const alt = { AC: 'sh-ac', TA: 'sh-ta', SH: 'sh-hl' }[k];
  const p2 = alt ? `${DL}/x_flag-icons-7.9.0/package/flags/4x3/${alt}.svg` : p;
  if (fs.existsSync(p2)) flags[k] = fs.readFileSync(p2, 'utf8'); else console.log('no flag', k);
}
// places whose flag is another place's flag (or that have none) are left out of the flag quizzes
{
  const by = {};
  for (const [k, v] of Object.entries(flags)) (by[v] ||= []).push(k);
  const rank = k => (countries[k].independent ? 0 : 2) + (countries[k].cldr ? 1 : 0);
  for (const ids of Object.values(by)) if (ids.length > 1) {
    ids.sort((a, b) => rank(a) - rank(b) || a.localeCompare(b));
    for (const k of ids.slice(1)) countries[k].flagOf = ids[0];
  }
  for (const k of Object.keys(countries)) if (!flags[k]) countries[k].flagOf = '';
  console.log('flag duplicates', Object.values(countries).filter(c => 'flagOf' in c).map(c => c.id + '->' + c.flagOf).join(' '));
}
fs.writeFileSync(`${OUT}/flags.json`, JSON.stringify(flags));
for (const [id, st] of Object.entries(JSON.parse(fs.readFileSync(new URL('./status.json', import.meta.url))))) if (countries[id]) countries[id].status = st;
fs.writeFileSync(`${OUT}/countries.json`, JSON.stringify(countries));
console.log('countries', Object.keys(countries).length, Object.values(countries).filter(c => c.dot).length, 'dots');
