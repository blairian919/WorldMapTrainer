import puppeteer from 'puppeteer-core';
import fs from 'fs';
const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage();
await p.setViewport({ width: 600, height: 600 });
fs.mkdirSync('/tmp/sflag_png', { recursive: true });
let sheet = '';
for (const f of fs.readdirSync('/tmp/sflags').sort()) {
  const k = f.slice(0, 2), svg = fs.readFileSync('/tmp/sflags/' + f);
  const src = 'data:image/svg+xml;base64,' + svg.toString('base64');
  await p.setContent(`<body style="margin:0;background:transparent"><img id="i" src="${src}" style="width:480px;display:block"></body>`);
  await p.waitForFunction(() => document.getElementById('i').complete);
  const el = await p.$('#i');
  await el.screenshot({ path: `/tmp/sflag_png/${k}.png`, omitBackground: true });
  sheet += `<figure style="display:inline-block;margin:4px;width:150px;font:11px sans-serif"><img src="${src}" style="width:150px;border:1px solid #ccc"><figcaption>${k}</figcaption></figure>`;
}
await p.setViewport({ width: 1600, height: 1200 });
await p.setContent(`<body style="margin:0">${sheet}</body>`);
await new Promise(r => setTimeout(r, 1500));
await p.screenshot({ path: '/tmp/sflag_sheet.png', fullPage: true });
await b.close();
