# Pull 2024 ACS 1-year state stats into states.json. Needs env var CENSUS_API_KEY.
import json, os, sys, urllib.request
K = os.environ['CENSUS_API_KEY']
site = sys.argv[1] if len(sys.argv) > 1 else '.'
def get(path, vars):
    u = f"https://api.census.gov/data/2024/acs/acs1{path}?get=NAME,{','.join(vars)}&for=state:*&key={K}"
    return json.load(urllib.request.urlopen(u, timeout=60))
raw = {}
for path, vs in [('', ['B19013_001E', 'B01002_001E', 'B25077_001E', 'B25064_001E']),
                 ('/subject', ['S1501_C02_015E', 'S1601_C02_003E', 'S1701_C03_001E', 'S0801_C01_046E']),
                 ('/profile', ['DP04_0046PE', 'DP05_0001E'])]:
    rows = get(path, vs)
    for r in rows[1:]:
        d = raw.setdefault(r[-1], {'name': r[0]})
        d.update(zip(rows[0][1:-1], r[1:-1]))
m = {'B19013_001E': ('inc', int), 'B01002_001E': ('mage', float), 'B25077_001E': ('home', int), 'B25064_001E': ('rent', int),
     'S1501_C02_015E': ('bach', float), 'S1601_C02_003E': ('olang', float), 'S1701_C03_001E': ('pov', float),
     'S0801_C01_046E': ('commute', float), 'DP04_0046PE': ('own', float), 'DP05_0001E': ('pop24', int)}
S = json.load(open(f'{site}/states.json'))
for s in S.values():
    c = raw.get(str(s['fips']).zfill(2))
    if c:
        for a, (b, f) in m.items(): s[b] = f(c[a])
json.dump(S, open(f'{site}/states.json', 'w'), ensure_ascii=False, separators=(',', ':'))
