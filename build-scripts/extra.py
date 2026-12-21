# Leaders (Factbook + Wikidata heads of government) and World Bank stats -> site/countries.json
import json, os, re, html, datetime
FB = '/home/user/build/dl/fbdata'
X = json.load(open('/tmp/iso2gec.json')); C = json.load(open('/home/user/site/countries.json'))
WB = json.load(open('/home/user/build/wb/wb.json'))
LR = json.load(open('/home/user/build/figs/leaders_raw.json'))
KEEP = {'UK', 'US', 'USSR', 'UN', 'EU', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XVI', 'MBS', 'AL'}
def clean(t):
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t or ''))
    t = re.sub(r"\b([A-ZÀ-Ý][A-ZÀ-Ý'\-]+)\b", lambda m: m.group(1) if m.group(1) in KEEP else m.group(1).title(), t)
    return re.sub(r'\s+', ' ', t).strip().strip(';').strip()
def simplify(t):
    t = re.sub(r';?\s*(represented by|note)\b[^;]*', '', t)
    parts = [p.strip() for p in t.split(';') if p.strip()]
    return '; '.join(parts[:2])
CH = []
OVR = {'SY': ('President Ahmed al-Sharaa (since 29 January 2025)', ''), 'VA': ('Pope Leo XIV (since 8 May 2025)', ''), 'XK': ('', 'Prime Minister Albin Kurti (since 22 March 2021)'), 'MG': ('President Michael Randrianirina (since 17 October 2025)', 'Prime Minister Mamitiana Rajaonarison (since 15 March 2026)')}
def fmtdate(d):
    try: return datetime.date.fromisoformat(d).strftime('%-d %B %Y')
    except Exception: return ''
for k, c in C.items():
    for f in ('hos', 'hog', 'lit', 'net', 'fert', 'elec', 'forest', 'co2', 'gdptot', 'stY'): c.pop(f, None)
    p = f'{FB}/{X.get(k, "??")}.json'
    E = json.load(open(p)).get('Government', {}).get('Executive branch', {}) if os.path.exists(p) else {}
    hos = simplify(clean(E.get('chief of state', {}).get('text', '')))
    hog = simplify(clean(E.get('head of government', {}).get('text', '')))
    import unicodedata
    nd = lambda t: unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().lower()
    last = lambda n: nd(n.split(',')[0]).split()[-1] if n.split() else ''
    def merge(fbv, field):
        wd = sorted([x for x in LR.get(field, {}).get(k, []) if not re.fullmatch(r'Q\d+', x[0]) and x[1] >= '2025-12-15'], key=lambda x: x[1], reverse=True)[:1]
        if wd and c['independent']:
            names = [w[0] for w in wd]
            if not fbv or not any(last(n) and last(n) in nd(fbv) for n in names):
                CH.append((k, field, fbv, names))
                m = re.match(r'(?:Transitional |Interim |Acting |Caretaker )?((?:President of the Swiss Confederation|Prime Minister|President|Chancellor|King|Queen|Emperor|Grand Duke|Prince|Sultan|Emir|Premier|Pope|Taoiseach|Supreme Leader|Chairman|Chairperson))\b', fbv or '')
                t = (m.group(1) + ' ') if m and not (wd[0][0].startswith(m.group(1).split()[-1])) else ''
                return '; '.join(f"{t}{n}{' (since ' + fmtdate(s) + ')' if fmtdate(s) else ''}" for n, s in wd[:2])
        return fbv
    hos, hog = merge(hos, 'hos'), merge(hog, 'hog')
    hos, hog = hos.rstrip(','), hog.rstrip(',')
    if k in OVR: hos, hog = OVR[k]
    if hos: c['hos'] = hos
    if hog and hog != hos: c['hog'] = hog
    w = (WB.get(c['a3'], {}) if c.get('a3') else {}) or (WB.get('XKX', {}) if k == 'XK' else {})
    w = {f: v for f, v in w.items() if int(v[1]) >= (2000 if f == 'lit' else 2015)}
    for f in ('gdp', 'life', 'urban'):
        if f in w: c[f] = round(w[f][0], 1 if f != 'gdp' else 0)
    for f in ('lit', 'net', 'fert', 'elec', 'forest', 'co2', 'gdptot'):
        if f in w: c[f] = round(w[f][0], 2 if f in ('fert', 'co2') else 1) if f != 'gdptot' else round(w[f][0])
    if w: c['stY'] = max(int(v[1]) for v in w.values())
for x in CH: print('WD>', x)
json.dump(C, open('/home/user/site/countries.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for k in ['US', 'GB', 'FR', 'AD', 'CH', 'JP', 'MX', 'GL', 'VA', 'SY', 'MG', 'BD', 'DE', 'XK', 'PR', 'TW']:
    c = C[k]; print(k, '|', c.get('hos'), '|', c.get('hog'), '|', c.get('gdp'), c.get('net'), c.get('lit'))
print(sum('hos' in c for c in C.values()), sum('net' in c for c in C.values()))
