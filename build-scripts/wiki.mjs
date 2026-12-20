// Fetch Wikipedia summaries for every country and water body; writes wiki.json
import fs from 'fs';
const SITE = process.argv[2];
const C = JSON.parse(fs.readFileSync(`${SITE}/countries.json`));
const W = JSON.parse(fs.readFileSync(`${SITE}/water.json`)).objects.water.geometries;
const over = { GE: 'Georgia (country)', CD: 'Democratic Republic of the Congo', CG: 'Republic of the Congo', IE: 'Republic of Ireland', FM: 'Federated States of Micronesia', MF: 'Collectivity of Saint Martin', PS: 'State of Palestine', SH: 'Saint Helena, Ascension and Tristan da Cunha', UM: 'United States Minor Outlying Islands', HM: 'Heard Island and McDonald Islands', CI: 'Ivory Coast', VA: 'Vatican City', TR: 'Turkey', CZ: 'Czech Republic', CV: 'Cape Verde', SJ: 'Svalbard and Jan Mayen', AX: 'Åland', BQ: 'Caribbean Netherlands', GS: 'South Georgia and the South Sandwich Islands', TF: 'French Southern and Antarctic Lands', PN: 'Pitcairn Islands', MO: 'Macau', HK: 'Hong Kong', KP: 'North Korea', KR: 'South Korea', CC: 'Cocos (Keeling) Islands', NE: 'Niger', JO: 'Jordan', TL: 'East Timor', MM: 'Myanmar', SZ: 'Eswatini', AQ: 'Antarctica', GM: 'The Gambia', BS: 'The Bahamas', VI: 'United States Virgin Islands', BL: 'Saint Barthélemy' };
const wover = { 'Pearl River (Xi)': 'Pearl River', 'Rio Negro': 'Rio Negro (Amazon)', Colorado: 'Colorado River', Ob: 'Ob River', Don: 'Don (river)', Orange: 'Orange River', Po: 'Po (river)', Ural: 'Ural River', Senegal: 'Senegal River', Columbia: 'Columbia River', Hudson: 'Hudson River', Nelson: 'Nelson River', Mackenzie: 'Mackenzie River', Darling: 'Darling River', Murray: 'Murray River', Madeira: 'Madeira River', Uruguay: 'Uruguay River', Niger: 'Niger River', Congo: 'Congo River', Amazon: 'Amazon River', Volga: 'Volga', Lena: 'Lena (river)', Indus: 'Indus River', Ganges: 'Ganges', Fraser: 'Fraser River', Angara: 'Angara', Thames: 'River Thames', Seine: 'Seine', Loire: 'Loire', Elbe: 'Elbe', Rhine: 'Rhine', Danube: 'Danube', Nile: 'Nile', 'Blue Nile': 'Blue Nile', Tigris: 'Tigris', Euphrates: 'Euphrates', Yangtze: 'Yangtze', Mekong: 'Mekong', Godavari: 'Godavari River', Magdalena: 'Magdalena River', Okavango: 'Okavango River', Ubangi: 'Ubangi River', Indigirka: 'Indigirka', Kolyma: 'Kolyma (river)', Oder: 'Oder', Tisza: 'Tisza', Rhône: 'Rhône', Vistula: 'Vistula', Dnieper: 'Dnieper', 'Yellow River': 'Yellow River', 'Amu Darya': 'Amu Darya', 'Syr Darya': 'Syr Darya', Salween: 'Salween River', Xingu: 'Xingu River', Tocantins: 'Tocantins River', Limpopo: 'Limpopo River', Zambezi: 'Zambezi', Orinoco: 'Orinoco', Yukon: 'Yukon River', Irtysh: 'Irtysh', Yenisey: 'Yenisey', Amur: 'Amur', Paraná: 'Paraná River', 'São Francisco': 'São Francisco River', Ohio: 'Ohio River', Missouri: 'Missouri River', Mississippi: 'Mississippi River', 'St. Lawrence': 'Saint Lawrence River', 'Rio Grande': 'Rio Grande', Irrawaddy: 'Irrawaddy River', Brahmaputra: 'Brahmaputra River', 'North Atlantic Ocean': 'Atlantic Ocean', 'South Atlantic Ocean': 'Atlantic Ocean', 'North Pacific Ocean': 'Pacific Ocean', 'South Pacific Ocean': 'Pacific Ocean', 'Lake Eyre': 'Kati Thanda–Lake Eyre', 'Lake Mweru': 'Lake Mweru', 'Lake Albert': 'Lake Albert (Africa)', 'Lake Edward': 'Lake Edward', 'Lake Nicaragua': 'Lake Nicaragua', 'Lake Victoria': 'Lake Victoria', 'Bay of Campeche': 'Bay of Campeche', 'Black Sea': 'Black Sea', 'Lake Chad': 'Lake Chad', 'Lake of the Woods': 'Lake of the Woods' };
const ST = fs.existsSync(`${SITE}/states.json`) ? JSON.parse(fs.readFileSync(`${SITE}/states.json`)) : {};
const sover = { GA: 'Georgia (U.S. state)', WA: 'Washington (state)', NY: 'New York (state)' };
const jobs = [
  ...Object.values(ST).map(t => ({ key: 's:' + t.id, title: sover[t.id] || t.name, kind: 's' })),
  ...Object.values(C).map(c => ({ key: c.id, title: over[c.id] || c.name, kind: 'c' })),
  ...W.map(g => ({ key: 'w:' + g.id, title: wover[g.properties.name] || g.properties.name, kind: g.properties.type })),
];
const out = fs.existsSync(`${SITE}/wiki.json`) ? JSON.parse(fs.readFileSync(`${SITE}/wiki.json`)) : {}; const bad = [];
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function get(title) {
  const r = await fetch('https://en.wikipedia.org/api/rest_v1/page/summary/' + encodeURIComponent(title.replace(/ /g, '_')) + '?redirect=true', { headers: { 'User-Agent': 'geo-learning-site-builder/1.0' } });
  if (r.status === 429) { await sleep(3000); return get(title); }
  if (!r.ok) { console.error(r.status, title); return null; } return r.json();
}
let i = 0;
async function worker() {
  while (i < jobs.length) {
    const j = jobs[i++];
    if (out[j.key]) continue;
    await sleep(250);
    let d = await get(j.title);
    if (d?.type === 'disambiguation' || !d) {
      const alt = j.kind === 'Rivers' ? j.title + ' River' : j.kind === 'c' ? j.title + ' (country)' : null;
      if (alt) d = await get(alt);
    }
    if (!d || d.type === 'disambiguation') { bad.push(j.key + ' ' + j.title); continue; }
    out[j.key] = { title: d.title, desc: d.description || '', extract: d.extract };
  }
}
await Promise.all(Array.from({ length: 2 }, worker));
fs.writeFileSync(`${SITE}/wiki.json`, JSON.stringify(out));
console.log('ok', Object.keys(out).length, 'bad', bad);
for (const [k, v] of Object.entries(out)) console.log(k.padEnd(28), '|', v.title, '|', v.desc);
