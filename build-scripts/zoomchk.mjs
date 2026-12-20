import fs from 'fs';
import * as tc from 'topojson-client';
import { geoMercator, geoPath } from 'd3-geo';
const t = JSON.parse(fs.readFileSync('/tmp/newbuild/world.json'));
const fc = tc.feature(t, t.objects.countries);
const col = { UA: '#5a82b3', RU: '#f15a30', SY: '#5a82b3', IL: '#f15a30', LB: '#ccc', JO: '#ddd', PS: '#999', EH: '#5a82b3', MA: '#f15a30', MR: '#ccc', DZ: '#ddd', EG: '#ddd' };
const views = [[[28, 43], [40, 48]], [[34, 31], [37.5, 34]], [[-18, 20.5], [-1, 36]]];
let html = '<body style="margin:0;background:#fff">';
for (const [[x0, y0], [x1, y1]] of views) {
  const box = { type: 'Feature', geometry: { type: 'MultiPoint', coordinates: [[x0, y0], [x1, y1]] } };
  const pr = geoMercator().fitSize([500, 500], box), path = geoPath(pr);
  html += `<svg width="500" height="500" style="border:1px solid #000;margin:4px">` + fc.features.map(f => `<path d="${path(f)}" fill="${col[f.id] || '#eee'}" stroke="#333" stroke-width="0.5"/>`).join('') + '</svg>';
}
fs.writeFileSync('/tmp/zoomchk.html', html);
