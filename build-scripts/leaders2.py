import json, sys, time
sys.path.insert(0, '/home/user/build/scripts')
from wd import sparql
Q = json.load(open('/home/user/build/figs/qids.json')); Q.update({'CY': 'Q229', 'XK': 'Q1246'})
raw = json.load(open('/home/user/build/figs/leaders_raw.json'))
inv = {}
for k, q in Q.items(): inv.setdefault(q, k)
vals = ' '.join('wd:' + q for q in inv)
LANG = 'en,mul,es,fr,de,pt,it,ru'
def run(prop, values, keyof):
    r = sparql(f'''SELECT ?c ?pLabel ?start WHERE {{ VALUES ?c {{ {values} }}
      ?c p:{prop} ?st. ?st ps:{prop} ?p. FILTER NOT EXISTS {{ ?st pq:P582 [] }} FILTER NOT EXISTS {{ ?st wikibase:rank wikibase:DeprecatedRank }}
      OPTIONAL {{ ?st pq:P580 ?start }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "{LANG}". }} }}''', tries=8)
    if r is None: return None
    out = {}
    for b in r:
        k = keyof(b['c']['value'].split('/')[-1])
        out.setdefault(k, []).append((b['pLabel']['value'], b.get('start', {}).get('value', '')[:10]))
    return out
for prop, name in (('P35', 'hos'), ('P6', 'hog')):
    if raw.get(name) and name == 'hog' and not any(v[0][0].startswith('Q') and v[0][0][1:].isdigit() for v in raw[name].values()): continue
    o = run(prop, vals, lambda q: inv[q])
    print(name, None if o is None else len(o), flush=True)
    if o is not None: raw[name] = o
    json.dump(raw, open('/home/user/build/figs/leaders_raw.json', 'w'), ensure_ascii=False)
    time.sleep(5)
st = sparql(f'''SELECT ?c ?code ?pLabel ?start ?party WHERE {{ ?c wdt:P31 wd:Q35657; wdt:P5087 ?code; p:P6 ?st. ?st ps:P6 ?p. FILTER NOT EXISTS {{ ?st pq:P582 [] }}
  OPTIONAL {{ ?st pq:P580 ?start }} OPTIONAL {{ ?p wdt:P102 ?pt. ?pt rdfs:label ?party FILTER(lang(?party)="en") }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}''', tries=8)
if st is not None:
    S = json.load(open('/home/user/site/states.json')); fips = {v['fips']: k for k, v in S.items()}
    g = {}
    for b in st:
        k = fips.get(b['code']['value'])
        if k: g.setdefault(k, (b['pLabel']['value'], b.get('start', {}).get('value', '')[:10]))
    raw['gov'] = g; print('governors', len(g))
json.dump(raw, open('/home/user/build/figs/leaders_raw.json', 'w'), ensure_ascii=False)
for k in ['US', 'GB', 'FR', 'MX', 'CH', 'AD', 'SM', 'SY', 'VA', 'GL', 'PR', 'TW', 'PS']:
    print(k, raw.get('hos', {}).get(k), '|', raw.get('hog', {}).get(k))
print(raw.get('gov', {}).get('CA'), raw.get('gov', {}).get('TX'))
