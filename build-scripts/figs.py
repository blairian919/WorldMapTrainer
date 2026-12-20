# Best-known deceased people for each place (Wikidata): citizens for countries, people born there for territories and US states
import json, sys, time, os
sys.path.insert(0, '/home/user/build/scripts')
from wd import sparql
C = json.load(open('/home/user/site/countries.json'))
ST = json.load(open('/home/user/site/states.json'))
Q = json.load(open('/home/user/build/figs/qids.json'))
Q.update({'CY': 'Q229', 'IC': 'Q5813', 'XK': 'Q1246', 'AC': 'Q46197', 'TA': 'Q220982', 'SH': 'Q34497', 'DG': 'Q184851', 'CP': 'Q161258'})
OUT = '/home/user/build/figs/figs.json'
out = json.load(open(OUT)) if os.path.exists(OUT) else {}
def q(qid, mode, minsl):
    rel = f'wdt:P27 wd:{qid}' if mode == 'cit' else f'wdt:P19/wdt:P131* wd:{qid}'
    flt = f'FILTER(?sl > {minsl})' if minsl else ''
    return f'''SELECT ?p ?pLabel ?pDescription ?sl ?b ?d ?t WHERE {{
  {{ SELECT DISTINCT ?p ?sl WHERE {{ ?p {rel}; wdt:P31 wd:Q5; wdt:P570 []; wikibase:sitelinks ?sl. {flt} }} ORDER BY DESC(?sl) LIMIT 6 }}
  OPTIONAL {{ ?p wdt:P569 ?b }} OPTIONAL {{ ?p wdt:P570 ?d }}
  OPTIONAL {{ ?a schema:about ?p; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?t }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }} ORDER BY DESC(?sl)'''
def yr(v):
    if not v: return None
    s = v[:5] if v.startswith('-') else v[:4]
    try: return int(s)
    except: return None
jobs = []
for k, c in C.items():
    if k in Q: jobs.append((k, Q[k], 'cit' if c['independent'] or k in ('TW', 'PS', 'XK') else 'born', c['population'] or 0))
EA = None
stq = sparql('SELECT ?s ?code WHERE { ?s wdt:P31 wd:Q35657; wdt:P5087 ?code }') or []
FIPS = {b['code']['value']: b['s']['value'].split('/')[-1] for b in stq}
for k, s in ST.items():
    qid = FIPS.get(s.get('fips', '')) if isinstance(s, dict) else None
    if qid: jobs.append(('s:' + k, qid, 'born', 0))
print('jobs', len(jobs), 'states', len(FIPS), flush=True)
for key, qid, mode, pop in jobs:
    if key in out: continue
    minsl = 150 if pop > 100e6 else 90 if pop > 30e6 else 50 if pop > 5e6 else 20 if pop > 5e5 else 0
    if mode == 'born' and key.startswith('s:'): minsl = 40
    r, m, tried = None, minsl, set()
    while m not in tried:
        tried.add(m)
        r2 = sparql(q(qid, mode, m), tries=3)
        if r2 is None: m = m * 2 if m else 10; time.sleep(10); continue   # timed out: narrow
        if r is None or len(r2) > len(r): r = r2
        if len(r2) >= 6 or m == 0: break
        m = m // 3 if m > 5 else 0; time.sleep(3)                      # too few: widen
    if r is None: print(key, 'FAIL', flush=True); continue
    seen, L = set(), []
    for b in r:
        p = b['p']['value'].split('/')[-1]
        if p in seen: continue
        seen.add(p)
        L.append({'name': b['pLabel']['value'], 'desc': b.get('pDescription', {}).get('value', ''), 'b': yr(b.get('b', {}).get('value')), 'd': yr(b.get('d', {}).get('value')), 't': b.get('t', {}).get('value', '')})
    out[key] = L
    print(key, len(L), '|', '; '.join(x['name'] for x in L), flush=True)
    json.dump(out, open(OUT, 'w'), ensure_ascii=False)
    time.sleep(5)
print('done', len(out), flush=True)
