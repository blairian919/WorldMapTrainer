import json, sys
sys.path.insert(0, '/home/user/build/scripts')
from wd import sparql
Q = json.load(open('/home/user/build/figs/qids.json')); Q.update({'CY': 'Q229', 'XK': 'Q1246'})
inv = {}
for k, q in Q.items(): inv.setdefault(q, k)
vals = ' '.join('wd:' + q for q in inv)
def run(prop):
    r = sparql(f'''SELECT ?c ?p ?pLabel ?start ?oLabel WHERE {{ VALUES ?c {{ {vals} }}
      ?c p:{prop} ?st. ?st ps:{prop} ?p. FILTER NOT EXISTS {{ ?st pq:P582 [] }} FILTER NOT EXISTS {{ ?st wikibase:rank wikibase:DeprecatedRank }}
      OPTIONAL {{ ?st pq:P580 ?start }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}''', tries=6)
    out = {}
    for b in r or []:
        k = inv[b['c']['value'].split('/')[-1]]
        out.setdefault(k, []).append((b['pLabel']['value'], b.get('start', {}).get('value', '')[:10]))
    return out
hos, hog = run('P35'), run('P6')
json.dump({'hos': hos, 'hog': hog}, open('/home/user/build/figs/leaders_raw.json', 'w'), ensure_ascii=False)
for k in ['US', 'GB', 'FR', 'DE', 'JP', 'CN', 'IN', 'RU', 'CA', 'AU', 'BR', 'MX', 'GL', 'PR', 'XK', 'SY', 'MG', 'BD', 'VA', 'CH']:
    print(k, hos.get(k), '|', hog.get(k))
print(len(hos), len(hog))
