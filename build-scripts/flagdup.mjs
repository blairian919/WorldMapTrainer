import puppeteer from 'puppeteer-core';
import fs from 'fs';
const flags = JSON.parse(fs.readFileSync('/tmp/newbuild/flags.json'));
const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage();
await p.setContent('<canvas id=c width=48 height=36></canvas>');
const out = await p.evaluate(async flags => {
  const c = document.getElementById('c'), x = c.getContext('2d'), res = {};
  for (const [k, svg] of Object.entries(flags)) {
    const img = new Image(); img.src = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(svg)));
    await img.decode().catch(() => {});
    x.clearRect(0, 0, 48, 36); x.drawImage(img, 0, 0, 48, 36);
    const d = x.getImageData(0, 0, 48, 36).data; let h = '';
    for (let i = 0; i < d.length; i += 16) h += (d[i] >> 4).toString(16) + (d[i + 1] >> 4).toString(16) + (d[i + 2] >> 4).toString(16);
    res[k] = h;
  }
  return res;
}, flags);
const by = {};
for (const [k, h] of Object.entries(out)) (by[h] ||= []).push(k);
const groups = Object.values(by).filter(g => g.length > 1);
console.log(JSON.stringify(groups));
fs.writeFileSync('/tmp/flaggroups.json', JSON.stringify(groups));
await b.close();
