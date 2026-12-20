# Culture facts from the CIA World Factbook (public domain) -> site/culturefb.json
import json, os, re, html
FB = '/home/user/build/dl/fbdata'
X = json.load(open('/tmp/iso2gec.json')); C = json.load(open('/home/user/site/countries.json'))
def clean(t):
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t or ''))
    t = re.sub(r'\b([A-Z][A-Z\'\-]{1,})\b', lambda m: m.group(1).title() if m.group(1) not in ('UK', 'US', 'USSR', 'UN', 'EU', 'II', 'III', 'IV', 'VI', 'VII', 'VIII', 'XIV', 'XVI') else m.group(1), t)
    return re.sub(r'\s+', ' ', t).strip().strip(';').strip()
def cap(t): return t[:1].upper() + t[1:] if t else t
out = {}
for k, c in C.items():
    p = f'{FB}/{X.get(k, "??")}.json'
    if not os.path.exists(p): continue
    d = json.load(open(p)); G, P = d.get('Government', {}), d.get('People and Society', {})
    e = {}
    v = clean(G.get('National symbol(s)', {}).get('text')); 
    if v: e['symbols'] = cap(v)
    v = clean(G.get('National color(s)', {}).get('text'))
    if v: e['colors'] = cap(v)
    A = G.get('National anthem(s)', {})
    t = clean(A.get('title', {}).get('text'))
    if t:
        h = clean(A.get('history', {}).get('text'))
        t = t.replace('(“', '(').replace('”)', ')')
        e['anthem'] = t + (f'. {cap(h)}' if h else '')
    v = clean(G.get('National holiday', {}).get('text'))
    if v: e['holiday'] = cap(v)
    v = clean(P.get('Religions', {}).get('text'))
    if v: e['religions'] = cap(v)
    v = clean(P.get('Ethnic groups', {}).get('text'))
    if v: e['ethnic'] = cap(v)
    H = G.get('National heritage', {})
    tot = clean(H.get('total World Heritage Sites', {}).get('text'))
    sel = clean(H.get('selected World Heritage Site locales', {}).get('text'))
    if tot:
        tot = re.sub(r';?\s*note\b.*', '', tot); tot = re.sub(r'^(\d+)\s*\(', r'\1 (', tot)
        e['heritage'] = tot
        if sel: e['sites'] = [re.sub(r'\s*\([cnm]\)\s*$', '', s).strip() for s in re.split(r';\s*', sel) if s.strip()][:8]
    if e: out[k] = e
json.dump(out, open('/home/user/site/culturefb.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out)); print(json.dumps(out['JP'], ensure_ascii=False, indent=1)[:1500]); print(out['GB'].get('anthem')); print(out['DK'].get('holiday'))
