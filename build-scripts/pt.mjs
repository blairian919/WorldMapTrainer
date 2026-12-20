import fs from 'fs';
import * as tc from 'topojson-client';
import { geoContains } from 'd3-geo';
const t = JSON.parse(fs.readFileSync('/tmp/newbuild/world.json'));
const fc = tc.feature(t, t.objects.countries);
const pts = { Tiraspol: [29.63, 46.84], Laayoune: [-13.2, 27.15], Dakhla: [-15.9, 23.7], Tskhinvali: [43.96, 42.23],  Crimea_Simferopol: [34.1, 44.95], Sevastopol: [33.52, 44.6], Donetsk: [37.8, 48.0], Abyei: [28.4, 9.6], Hala_ib: [35.6, 22.2], Bir_Tawil: [33.7, 21.8], Essequibo: [-59.5, 6.0], Aksai_Chin: [79.5, 35.2], Arunachal: [93.6, 27.9], Golan: [35.75, 33.0], WestBank: [35.25, 31.9], Gaza: [34.4, 31.45], Transnistria: [29.6, 47.0], Abkhazia: [41.0, 43.0], NKarabakh: [46.75, 39.8], Kosovo: [21.0, 42.6], Taiwan: [121, 23.7] };
for (const [n, p] of Object.entries(pts)) console.log(n, fc.features.filter(f => geoContains(f, p)).map(f => f.id).join(',') || '(none)');
