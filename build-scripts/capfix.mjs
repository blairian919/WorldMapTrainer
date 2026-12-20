import fs from 'fs';
const F = '/home/user/build/capimg.json'; const d = JSON.parse(fs.readFileSync(F));
const fix = { DJ: 'Djibouti (city)', LU: 'Luxembourg City', GI: 'Rock of Gibraltar', MC: 'Monaco-Ville', SG: 'Marina Bay, Singapore', VA: "St. Peter's Square", SH: 'Jamestown, Saint Helena' };
const sleep = ms => new Promise(r => setTimeout(r, ms));
for (const [k, t] of Object.entries(fix)) {
  for (let a = 0; a < 6; a++) {
    const r = await fetch('https://en.wikipedia.org/api/rest_v1/page/summary/' + encodeURIComponent(t.replace(/ /g, '_')), { headers: { 'User-Agent': 'geo-learning-site-builder/1.0' } });
    if (r.status === 429) { await sleep(8000); continue; }
    const j = await r.json(); console.log(k, j.title, j.thumbnail?.source?.split('/').pop().slice(0, 60));
    if (j.thumbnail) d[k] = { city: d[k]?.city || 'Jamestown', title: j.title, thumb: j.thumbnail.source, desc: j.description || '' };
    break;
  }
  await sleep(1000);
}
delete d.AX;
fs.writeFileSync(F, JSON.stringify(d, null, 1));
