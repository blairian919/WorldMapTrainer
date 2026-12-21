import puppeteer from 'puppeteer-core';
import fs from 'fs';
const NM = '/home/user/build/scripts/node_modules/';
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const page = await browser.newPage();
await page.setViewport({ width: 390, height: 844, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
await page.setRequestInterception(true);
page.on('request', r => {
  const u = r.url();
  if (u.includes('d3.min.js')) return r.respond({ contentType: 'text/javascript', body: fs.readFileSync(NM + 'd3/dist/d3.min.js') });
  if (u.includes('topojson-client')) return r.respond({ contentType: 'text/javascript', body: fs.readFileSync(NM + 'topojson-client/dist/topojson-client.min.js') });
  if (u.includes('fonts.g')) return r.respond({ status: 200, body: '' });
  r.continue();
});
page.on('pageerror', e => console.log('PAGEERR', e.message));
page.on('console', m => console.log('console', m.text()));
await page.goto('http://localhost:8765/index.html', { waitUntil: 'networkidle0' });
const steps = JSON.parse(process.argv[2] || '[]');
let i = 0;
for (const s of steps) {
  if (s.click) await page.click(s.click);
  if (s.eval) console.log('eval', JSON.stringify(await page.evaluate(s.eval)));
  if (s.wait) await new Promise(r => setTimeout(r, s.wait));
  if (s.shot) await page.screenshot({ path: `/tmp/shot-${s.shot}.png` });
}
await browser.close();
