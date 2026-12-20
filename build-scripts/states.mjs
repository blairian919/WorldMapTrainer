// Builds states.json and usmap.json (us-atlas states + county counts)
import fs from 'fs';
import * as tc from 'topojson-client';
const DL = process.argv[2], OUT = process.argv[3];
// fips, abbr, name, capital, largest city, statehood (date), nickname, census region, 2020 census population
const rows = `01|AL|Alabama|Montgomery|Huntsville|December 14, 1819|Yellowhammer State|South|5024279
02|AK|Alaska|Juneau|Anchorage|January 3, 1959|The Last Frontier|West|733391
04|AZ|Arizona|Phoenix|Phoenix|February 14, 1912|Grand Canyon State|West|7151502
05|AR|Arkansas|Little Rock|Little Rock|June 15, 1836|The Natural State|South|3011524
06|CA|California|Sacramento|Los Angeles|September 9, 1850|Golden State|West|39538223
08|CO|Colorado|Denver|Denver|August 1, 1876|Centennial State|West|5773714
09|CT|Connecticut|Hartford|Bridgeport|January 9, 1788|Constitution State|Northeast|3605944
10|DE|Delaware|Dover|Wilmington|December 7, 1787|The First State|South|989948
12|FL|Florida|Tallahassee|Jacksonville|March 3, 1845|Sunshine State|South|21538187
13|GA|Georgia|Atlanta|Atlanta|January 2, 1788|Peach State|South|10711908
15|HI|Hawaii|Honolulu|Honolulu|August 21, 1959|Aloha State|West|1455271
16|ID|Idaho|Boise|Boise|July 3, 1890|Gem State|West|1839106
17|IL|Illinois|Springfield|Chicago|December 3, 1818|Prairie State|Midwest|12812508
18|IN|Indiana|Indianapolis|Indianapolis|December 11, 1816|Hoosier State|Midwest|6785528
19|IA|Iowa|Des Moines|Des Moines|December 28, 1846|Hawkeye State|Midwest|3190369
20|KS|Kansas|Topeka|Wichita|January 29, 1861|Sunflower State|Midwest|2937880
21|KY|Kentucky|Frankfort|Louisville|June 1, 1792|Bluegrass State|South|4505836
22|LA|Louisiana|Baton Rouge|New Orleans|April 30, 1812|Pelican State|South|4657757
23|ME|Maine|Augusta|Portland|March 15, 1820|Pine Tree State|Northeast|1362359
24|MD|Maryland|Annapolis|Baltimore|April 28, 1788|Old Line State|South|6177224
25|MA|Massachusetts|Boston|Boston|February 6, 1788|Bay State|Northeast|7029917
26|MI|Michigan|Lansing|Detroit|January 26, 1837|Great Lakes State|Midwest|10077331
27|MN|Minnesota|Saint Paul|Minneapolis|May 11, 1858|North Star State|Midwest|5706494
28|MS|Mississippi|Jackson|Jackson|December 10, 1817|Magnolia State|South|2961279
29|MO|Missouri|Jefferson City|Kansas City|August 10, 1821|Show-Me State|Midwest|6154913
30|MT|Montana|Helena|Billings|November 8, 1889|Treasure State|West|1084225
31|NE|Nebraska|Lincoln|Omaha|March 1, 1867|Cornhusker State|Midwest|1961504
32|NV|Nevada|Carson City|Las Vegas|October 31, 1864|Silver State|West|3104614
33|NH|New Hampshire|Concord|Manchester|June 21, 1788|Granite State|Northeast|1377529
34|NJ|New Jersey|Trenton|Newark|December 18, 1787|Garden State|Northeast|9288994
35|NM|New Mexico|Santa Fe|Albuquerque|January 6, 1912|Land of Enchantment|West|2117522
36|NY|New York|Albany|New York City|July 26, 1788|Empire State|Northeast|20201249
37|NC|North Carolina|Raleigh|Charlotte|November 21, 1789|Tar Heel State|South|10439388
38|ND|North Dakota|Bismarck|Fargo|November 2, 1889|Peace Garden State|Midwest|779094
39|OH|Ohio|Columbus|Columbus|March 1, 1803|Buckeye State|Midwest|11799448
40|OK|Oklahoma|Oklahoma City|Oklahoma City|November 16, 1907|Sooner State|South|3959353
41|OR|Oregon|Salem|Portland|February 14, 1859|Beaver State|West|4237256
42|PA|Pennsylvania|Harrisburg|Philadelphia|December 12, 1787|Keystone State|Northeast|13002700
44|RI|Rhode Island|Providence|Providence|May 29, 1790|Ocean State|Northeast|1097379
45|SC|South Carolina|Columbia|Charleston|May 23, 1788|Palmetto State|South|5118425
46|SD|South Dakota|Pierre|Sioux Falls|November 2, 1889|Mount Rushmore State|Midwest|886667
47|TN|Tennessee|Nashville|Nashville|June 1, 1796|Volunteer State|South|6910840
48|TX|Texas|Austin|Houston|December 29, 1845|Lone Star State|South|29145505
49|UT|Utah|Salt Lake City|Salt Lake City|January 4, 1896|Beehive State|West|3271616
50|VT|Vermont|Montpelier|Burlington|March 4, 1791|Green Mountain State|Northeast|643077
51|VA|Virginia|Richmond|Virginia Beach|June 25, 1788|Old Dominion|South|8631393
53|WA|Washington|Olympia|Seattle|November 11, 1889|Evergreen State|West|7705281
54|WV|West Virginia|Charleston|Charleston|June 20, 1863|Mountain State|South|1793716
55|WI|Wisconsin|Madison|Milwaukee|May 29, 1848|Badger State|Midwest|5893718
56|WY|Wyoming|Cheyenne|Cheyenne|July 10, 1890|Equality State|West|576851`.split('\n').map(l => l.split('|'));
const counties = JSON.parse(fs.readFileSync(`${DL}/x_us/package/counties-10m.json`));
const cc = {};
for (const g of counties.objects.counties.geometries) { const s = String(g.id).slice(0, 2); cc[s] = (cc[s] || 0) + 1; }
const sorted = rows.slice().sort((a, b) => new Date(a[5]) - new Date(b[5]));
const states = {};
for (const r of rows) {
  states[r[1]] = { id: r[1], fips: r[0], name: r[2], capital: r[3], largest: r[4], statehood: r[5], order: sorted.indexOf(r) + 1, nickname: r[6], region: r[7], population: +r[8], counties: cc[r[0]] || 0 };
}
fs.writeFileSync(`${OUT}/states.json`, JSON.stringify(states));
const us = JSON.parse(fs.readFileSync(`${DL}/x_us/package/states-10m.json`));
const f2a = Object.fromEntries(rows.map(r => [r[0], r[1]]));
us.objects.states.geometries = us.objects.states.geometries.filter(g => f2a[g.id]).map(g => ({ ...g, id: f2a[g.id], properties: undefined }));
delete us.objects.counties;
fs.writeFileSync(`${OUT}/usmap.json`, JSON.stringify(us));
console.log(Object.keys(states).length, 'states', Object.values(states).filter(s => !s.counties).map(s => s.id));
