// Find each capital's Wikipedia article and its lead photo URL; writes /home/user/build/capimg.json
import fs from 'fs';
const C = JSON.parse(fs.readFileSync('/home/user/site/countries.json'));
const OUT = '/home/user/build/capimg.json';
const out = fs.existsSync(OUT) ? JSON.parse(fs.readFileSync(OUT)) : {};
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function get(t) {
  const r = await fetch('https://en.wikipedia.org/api/rest_v1/page/summary/' + encodeURIComponent(t.replace(/ /g, '_')) + '?redirect=true', { headers: { 'User-Agent': 'geo-learning-site-builder/1.0' } });
  if (r.status === 429) { console.error('429'); await sleep(8000); return get(t); }
  return r.ok ? r.json() : null;
}
const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const fits = (d, c) => d && d.type !== 'disambiguation' && d.thumbnail && (norm((d.description || '') + ' ' + d.extract).includes(norm(c.name).split(/[ ,]/)[0]) || /capital/i.test(d.description || ''));
const jobs = Object.values(C).filter(c => c.capital.length && !out[c.id]);
let i = 0;
async function worker() {
  while (i < jobs.length) {
    const c = jobs[i++]; const cap = c.capital[0];
    await sleep(300);
    let d = await get(cap);
    if (!fits(d, c)) { await sleep(300); d = await get(`${cap}, ${c.name}`); }
    if (!fits(d, c)) { console.error('miss', c.id, cap, d?.title, d?.description); continue; }
    out[c.id] = { city: cap, title: d.title, thumb: d.thumbnail.source, desc: d.description || '' };
    fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
  }
}
await Promise.all([worker(), worker()]);
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
console.log('have', Object.keys(out).length, 'of', Object.values(C).filter(c => c.capital.length).length);
