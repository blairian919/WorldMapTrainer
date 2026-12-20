import fs from 'fs';
import * as tc from 'topojson-client';
import { geoCentroid, geoArea } from 'd3-geo';
const t = JSON.parse(fs.readFileSync('/tmp/newbuild/world.json'));
const fc = tc.feature(t, t.objects.countries);
for (const id of ['MA', 'EH', 'IL', 'SY', 'UA', 'RU']) {
  const g = fc.features.find(f => f.id === id).geometry;
  const ps = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  const small = ps.map(p => ({ c: geoCentroid({ type: 'Polygon', coordinates: p }).map(v => v.toFixed(2)), a: geoArea({ type: 'Polygon', coordinates: p }) * 6371 ** 2 })).filter(x => x.a < 300 && id !== 'RU');
  console.log(id, ps.length, 'polys; small:', small.map(x => x.c.join(',') + ' ' + x.a.toFixed(1) + 'km2').join(' | '));
}
