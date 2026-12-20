import puppeteer from 'puppeteer-core';
const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage(); await p.setViewport({ width: 1560, height: 520 });
await p.goto('file:///tmp/zoomchk.html'); await p.screenshot({ path: '/tmp/zoomchk.png' }); await b.close();
