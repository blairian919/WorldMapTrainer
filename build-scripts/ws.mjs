import fs from 'fs';
import * as tc from 'topojson-client';
import { geoContains, geoBounds, geoArea } from 'd3-geo';
for (const file of ['/home/user/site/world.json', '/tmp/newbuild/world.json']) {
  const t = JSON.parse(fs.readFileSync(file));
  const fc = tc.feature(t, t.objects.countries);
  const eh = fc.features.find(f => f.id === 'EH'), ma = fc.features.find(f => f.id === 'MA');
  console.log(file, 'EH', geoBounds(eh).map(p => p.map(v => v.toFixed(1))).join(' '), (geoArea(eh) * 6371 ** 2 | 0), 'MA', geoBounds(ma).map(p => p.map(v => v.toFixed(1))).join(' '), (geoArea(ma) * 6371 ** 2 | 0));
  for (const p of [[-12, 25], [-14, 24], [-10, 26.5], [-13.2, 27.15]]) console.log(p, fc.features.filter(f => geoContains(f, p)).map(f => f.id).join());
}
