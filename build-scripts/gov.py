# Government type, founding date and metrics from the CIA World Factbook (public domain; factbook/factbook.json mirror) -> merged into site/countries.json
import json, os, re, html
FB = '/home/user/build/dl/fbdata'
X = json.load(open('/tmp/iso2gec.json'))
C = json.load(open('/home/user/site/countries.json'))
def clean(t): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t or ''))).strip()
def num(t, pat=r'([\d,.]+)'):
    m = re.search(pat, t or ''); return float(m.group(1).replace(',', '')) if m else None
CAT = [  # (category, regex on factbook text), first match wins
 ('Military or transitional government', r'military|in transition|transitional|formerly'),
 ('One-party state', r'communist|authoritarian$'),
 ('Theocracy', r'theocratic'),
 ('Absolute monarchy', r'absolute monarchy|ecclesiastical'),
 ('Constitutional monarchy', r'monarch|co-principality'),
 ('Directorial republic', r'confederation'),
 ('Semi-presidential republic', r'semi-presidential'),
 ('Parliamentary republic', r'parliamentary|mixed presidential-parliamentary|federal republic in free'),
 ('Presidential republic', r'presidential|federal republic'),
]
OVR = {  # changes since the Factbook's last edition, or gaps in it
 'MG': ('Military-led transitional government (since the October 2025 takeover)', 'Military or transitional government'),
 'GW': ('Military-led transitional government (since the November 2025 coup)', 'Military or transitional government'),
 'ML': ('Military-led transitional government (since 2020–21)', 'Military or transitional government'),
 'BF': ('Military-led transitional government (since 2022)', 'Military or transitional government'),
 'NE': ('Military-led transitional government (since 2023)', 'Military or transitional government'),
 'SD': ('Military-led government (civil war since 2023)', 'Military or transitional government'),
 'MM': ('Military-dominated government', 'Military or transitional government'),
 'PS': ('Semi-presidential republic (Palestinian Authority)', 'Semi-presidential republic'),
 'AQ': ('None: governed under the Antarctic Treaty', None),
 'CY': ('Presidential republic', 'Presidential republic'),
}
EST = {'PS': '15 November 1988 (independence declared)', 'TW': '1 January 1912 (Republic of China founded)'}
for k, c in C.items():
    for f in ('gov', 'gcat', 'est', 'estY', 'gdp', 'life', 'age', 'urban'): c.pop(f, None)
    path = f'{FB}/{X.get(k, "??")}.json'
    d = json.load(open(path)) if os.path.exists(path) else {}
    G, P, E = d.get('Government', {}), d.get('People and Society', {}), d.get('Economy', {})
    t = clean(G.get('Government type', {}).get('text', ''))
    t = re.sub(r';?\s*note\b.*$', '', t)
    t = re.sub(r'\s*\((?:since [^)]*|[A-Z][^)]*)\)', '', t) if not c['independent'] else re.sub(r'\s*\((?:since [^)]*|[A-Z][^)]*)\)', '', t)
    t = re.sub(r'; the United States does not recognize.*', '', t)
    t = re.sub(r'\s+that retains its chiefs of state in the form of a co-principality.*', ' with two co-princes (the President of France and the Bishop of Urgell)', t)
    if c['independent'] and 'republic' in t: t = t.replace('; a Commonwealth realm', '')
    gov = t[:1].upper() + t[1:] if t else ''
    cat = None
    if c['independent'] or k in ('TW', 'PS'):
        cat = next((n for n, r in CAT if re.search(r, t)), None)
    else:
        cat = 'Territory or dependency'
    if k in OVR: gov, cat = OVR[k][0], OVR[k][1] or cat
    if k == 'AQ': cat = None
    if gov: c['gov'] = gov
    if cat: c['gcat'] = cat
    ind = clean(G.get('Independence', {}).get('text', ''))
    if c['independent'] or k in EST:
        first = EST.get(k) or re.split(r';\s*notable earlier date', ind)[0]
        first = re.sub(r'^no official date of independence:\s*', '', first)
        first = first.split('; ')[0].strip()
        if first and not first.lower().startswith('none'):
            first = re.sub(r'^ca\. ', 'c. ', first)
            c['est'] = first[:1].upper() + first[1:]
            m = re.search(r'(\d{3,4})(\s*B\.C\.)?', first) or re.search(r'(\d{1,4})', first)
            if m: c['estY'] = -int(m.group(1)) if m.lastindex and m.group(2) else int(m.group(1))
    if c['independent'] and k == 'ET': c['est'] = 'Ancient: one of the oldest states in the world, never colonized'; c['estY'] = -100
    g = E.get('Real GDP per capita', {}); gk = next((x for x in g if x.startswith('Real GDP')), None)
    v = num(g[gk]['text'], r'\$([\d,]+)') if gk else None
    if v: c['gdp'] = v
    v = num(P.get('Life expectancy at birth', {}).get('total population', {}).get('text'))
    if v: c['life'] = v
    v = num(P.get('Median age', {}).get('total', {}).get('text'))
    if v: c['age'] = v
    v = num(P.get('Urbanization', {}).get('urban population', {}).get('text'))
    if v is not None: c['urban'] = v
json.dump(C, open('/home/user/site/countries.json', 'w'), ensure_ascii=False, separators=(',', ':'))
import collections
print(collections.Counter(c.get('gcat') for c in C.values()).most_common())
for k in ['US','FR','GB','ET','CH','AD','IR','KP','ER','VA','EG','DK','CN','TH','IT','ES','SM','GR','PT','GE','AM','HU','BE','IS']:
    c = C[k]; print(k, '|', c.get('gov'), '|', c.get('gcat'), '|', c.get('est'), '|', c.get('estY'))
print(sum('gdp' in c for c in C.values()), sum('life' in c for c in C.values()), sum('urban' in c for c in C.values()))
