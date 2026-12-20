import json, sys
sys.path.insert(0, '/home/user/build/scripts')
from wd import sparql
st = sparql('''SELECT ?code ?pLabel ?start ?partyLabel WHERE { ?c wdt:P31 wd:Q35657; wdt:P5087 ?code; p:P6 ?st. ?st ps:P6 ?p. FILTER NOT EXISTS { ?st pq:P582 [] } FILTER NOT EXISTS { ?st wikibase:rank wikibase:DeprecatedRank }
  OPTIONAL { ?st pq:P580 ?start } OPTIONAL { ?p wdt:P102 ?party }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }''', tries=4)
if st is None: print('failed'); sys.exit()
S = json.load(open('/home/user/site/states.json')); fips = {v['fips']: k for k, v in S.items()}
g = {}
for b in st:
    k = fips.get(b['code']['value']); s0 = b.get('start', {}).get('value', '')[:10]
    if k: g.setdefault(k, []).append((b['pLabel']['value'], s0, b.get('partyLabel', {}).get('value', '')))
json.dump(g, open('/home/user/build/figs/governors.json', 'w'), ensure_ascii=False)
print(len(g)); [print(k, v) for k, v in sorted(g.items())]
