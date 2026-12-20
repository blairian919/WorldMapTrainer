import json, sys
sys.path.insert(0, '/home/user/build/scripts')
from wd import sparql
Q = json.load(open('/home/user/build/figs/qids.json')); Q.update({'CY': 'Q229', 'XK': 'Q1246'})
inv = {}
for k, q in Q.items(): inv.setdefault(q, k)
vals = ' '.join('wd:' + q for q in inv)
r = sparql(f'''SELECT ?c ?pLabel ?start WHERE {{ VALUES ?c {{ {vals} }}
  ?c p:P35 ?st. ?st ps:P35 ?p. FILTER NOT EXISTS {{ ?st pq:P582 [] }} FILTER NOT EXISTS {{ ?st wikibase:rank wikibase:DeprecatedRank }}
  OPTIONAL {{ ?st pq:P580 ?start }} SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,mul,es,fr". }} }}''', tries=3)
if r:
    raw = json.load(open('/home/user/build/figs/leaders_raw.json')); o = {}
    for b in r: o.setdefault(inv[b['c']['value'].split('/')[-1]], []).append((b['pLabel']['value'], b.get('start', {}).get('value', '')[:10]))
    raw['hos'] = o; json.dump(raw, open('/home/user/build/figs/leaders_raw.json', 'w'), ensure_ascii=False); print('hos', len(o))
else: print('failed')
