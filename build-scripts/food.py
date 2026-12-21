# Foods and drinks per place from Wikipedia: List of national dishes, List of national drinks, US state foods/beverages
import json, re
D = '/home/user/build/food/'
wt = lambda t: json.load(open(D + t + '.json'))['parse']['wikitext']
C = json.load(open('/home/user/worldmaptrainer/countries.json')); W = json.load(open('/home/user/worldmaptrainer/wiki.json'))
def clean(s):
    s = re.sub(r'<ref[^>]*/>', '', s); s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S); s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\{\{(?:flag|flagu|flagcountry)\|([^}|]+)[^}]*\}\}', r'\1', s)
    s = re.sub(r'\{\{lang\|[^|]+\|([^}|]+)[^}]*\}\}', r'\1', s)
    for _ in range(3): s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:File|Image):[^\]]*\]\]', '', s)
    s = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', s); s = re.sub(r'\[\[([^\]]*)\]\]', r'\1', s)
    s = re.sub(r"'''?", '', s); s = re.sub(r'\[https?://\S+ ([^\]]*)\]', r'\1', s)
    return re.sub(r'\s+', ' ', s).strip(' :;,.')
def links(s):
    s = re.sub(r'<ref[^>]*/>', '', s); s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    out = []
    for m in re.finditer(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', s):
        if m.group(1).startswith(('File:', 'Image:')): continue
        t = clean(m.group(2) or m.group(1))
        if t and len(t) < 40: out.append(t[0].upper() + t[1:])
    return out
GEN = re.compile(r'^(Water|Alcohol|Alcoholic beverage|Drink|Beverage|Liquor|Cocktail|Fermented|Distilled|Brandy|Spirits?|Plant|Fruit|Sugar|Lime|Lemon|Honey|Milk|Yogurt|Corn|Wheat|Barley|Rice|Grape|Sweet potato(es)?|.*\b(County|Kingdom|Republic|Island|Islands|City|Province|State|century|language|people|cuisine|Cuisine)\b.*)$')
# name -> key
NAME = {}
for k, c in C.items():
    for n in [c['name'], c.get('official', '')] + [W.get(k, {}).get('title', '')]:
        if n: NAME[n.lower()] = k; NAME[n.lower().replace('the ', '')] = k
NAME.update({'united states': 'US', 'united kingdom': 'GB', 'ivory coast': 'CI', "côte d'ivoire": 'CI', 'czech republic': 'CZ', 'czechia': 'CZ', 'east timor': 'TL', 'timor-leste': 'TL',
    'democratic republic of the congo': 'CD', 'dr congo': 'CD', 'republic of the congo': 'CG', 'congo': 'CG', 'eswatini': 'SZ', 'swaziland': 'SZ', 'macau': 'MO', 'macao': 'MO', 'north korea': 'KP', 'south korea': 'KR',
    'russia': 'RU', 'vietnam': 'VN', 'laos': 'LA', 'syria': 'SY', 'iran': 'IR', 'bolivia': 'BO', 'venezuela': 'VE', 'tanzania': 'TZ', 'moldova': 'MD', 'brunei': 'BN', 'cape verde': 'CV', 'cabo verde': 'CV',
    'palestine': 'PS', 'state of palestine': 'PS', 'taiwan': 'TW', 'micronesia': 'FM', 'federated states of micronesia': 'FM', 'vatican city': 'VA', 'holy see': 'VA', 'gambia': 'GM', 'bahamas': 'BS',
    'netherlands': 'NL', 'philippines': 'PH', 'ireland': 'IE', 'republic of ireland': 'IE', 'georgia': 'GE', 'turkey': 'TR', 'türkiye': 'TR', 'kosovo': 'XK', 'north macedonia': 'MK', 'myanmar': 'MM', 'burma': 'MM',
    'saint kitts and nevis': 'KN', 'saint lucia': 'LC', 'saint vincent and the grenadines': 'VC', 'são tomé and príncipe': 'ST', 'sao tome and principe': 'ST', 'falkland islands': 'FK', 'faroe islands': 'FO',
    'hong kong': 'HK', 'puerto rico': 'PR', 'greenland': 'GL', 'curaçao': 'CW', 'korea, north': 'KP', 'korea, south': 'KR', 'roc': 'TW', 'scotland': None, 'tobago': None, 'easter island': None, 'ryukyu islands': None, 'asturias': None, 'catalonia': None, 'galicia': None, 'madrid': None, 'valencia': None, 'hawaii': None, 'cornwall': None, 'devon': None, 'shetland isles': None, 'wales': None, 'england': None, 'northern ireland': None})
def key(n):
    n = re.sub(r'^\**\s*', '', clean(n)); n = re.sub(r'^cuisine of ', '', n, flags=re.I)
    n = clean(n).lower().replace('the ', '', 1) if clean(n).lower().startswith('the ') else clean(n).lower()
    return NAME.get(n, NAME.get('the ' + n, 'MISS:' + n))
out = {}; miss = set()
# national dishes: "* [[Country]]: items"
for ln in wt('List_of_national_dishes').split('\n'):
    m = re.match(r'^\*\s*(\[\[[^\]]+\]\]|[^:]+?)\s*:\s*(.+)$', ln)
    if not m: continue
    k = key(m.group(1))
    if k is None: continue
    if k.startswith('MISS'): miss.add(k); continue
    items = [x for x in links(m.group(2)) if not GEN.match(x)] or [x.strip(' .') for x in re.split(r',|;| and | or |/', clean(m.group(2))) if 1 < len(x.strip()) < 45]
    o = out.setdefault(k, {}); o['food'] = list(dict.fromkeys(o.get('food', []) + [i[0].upper() + i[1:] for i in items]))[:6]
# national drinks: "*'''{{flag|X}}:''' text"
for ln in wt('National_drink').split('\n'):
    ln = re.sub(r'No official drink, however\s*', '', ln)
    m = re.match(r"^:?\*\s*'''\s*\{\{flag\|([^}|]+)[^}]*\}\}\s*:?\s*'''\s*:?\s*(.+)$", ln)
    if not m: continue
    k = key(m.group(1))
    if k is None: continue
    if k.startswith('MISS'): miss.add(k); continue
    if re.search(r"isn't|no official|technically", m.group(2), re.I): continue
    mk = re.sub(r'\[\[(?!File:|Image:)([^\]|]+)(?:\|([^\]]+))?\]\]', lambda q: '[[' + re.sub(r'\s*\([^)]*\)', '', q.group(2) or q.group(1)) + ']]', m.group(2))
    head = re.split(r"\s\(|\s(?:is|are|was|were|has|made|which)\s|\.\s|\s[–—-]\s", re.sub(r'<ref[^>]*>.*?</ref>|<ref[^>]*/>', '', mk, flags=re.S))[0]
    items = [x for x in links(head) if not GEN.match(x) and x.lower() not in NAME][:4] or [x.strip(' .') for x in re.split(r',|;| and | or ', clean(head)) if 1 < len(x.strip()) < 40 and x.strip().lower() not in NAME][:4] or ([clean(m.group(2))] if len(clean(m.group(2))) < 40 else [])
    o = out.setdefault(k, {}); o['drink'] = list(dict.fromkeys(o.get('drink', []) + [i[0].upper() + i[1:] for i in items]))[:5]
# US states
SN = {W[k]['title'].split(' (')[0].lower(): k for k in W if k.startswith('s:')}
def rows(w):
    st = None
    for blk in w.split('\n|-'):
        h = re.search(r'^!\s*(?:rowspan="?\d+"?\s*\|)?\s*(\[\[[^\]]+\]\])', blk.strip(), re.M) or re.search(r'^\|\s*(?:rowspan="?\d+"?\s*\|)?\s*(\[\[[^\]]+\]\])\s*(?:\|\||\n)', blk.strip())
        if h and clean(h.group(1)).lower() in SN: st = SN[clean(h.group(1)).lower()]
        cells = [clean(c) for c in re.split(r'\|\||\n\|', blk) if c.strip()]
        yield st, cells
st = None
for blk in wt('List_of_U.S._state_foods').split('\n|-'):
    h = re.search(r'!\s*(?:rowspan="?\d+"?\s*\|)?\s*\[\[([^\]|]+)(?:\|[^\]]*)?\]\]', blk)
    if h and h.group(1).split(' (')[0].lower() in SN: st = SN[h.group(1).split(' (')[0].lower()]
    t = re.search(r'\|\s*(State [A-Za-z ]+?)\s*(?:\|\||\n)', blk)
    if not st or not t: continue
    rest = blk[t.end():]; l = links(rest.split('||')[0] if '||' in rest else rest.split('\n')[0]) or links(rest)
    name = (l[0] if l else clean(re.split(r'\|\||\n', rest)[0])).lstrip('| ')
    if not name or name.startswith('File'): continue
    typ = t.group(1)[6:].strip().lower()
    if re.search(r'drink|beverage|spirit|liquor|wine|juice', typ): continue
    o = out.setdefault(st, {}); f = o.setdefault('food', [])
    if len(f) < 8 and not any(x.startswith(name) for x in f): f.append(name if typ in name.lower() else name + ' (' + typ + ')')
for st, cells in rows(wt('List_of_U.S._state_beverages')):
    if not st: continue
    cells = [c for c in cells if c and not re.fullmatch(r'\d{4}.*', c) and c.lower() not in SN and not c.startswith(('rowspan', 'class', '!'))]
    if cells:
        o = out.setdefault(st, {}); d = o.setdefault('drink', [])
        c0 = re.sub(r'\s*\(state [^)]*\)', '', cells[0]); d.append(c0) if c0 not in d else None
json.dump(out, open('/home/user/build/food/food.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), 'places;', sum('food' in v for v in out.values()), 'food;', sum('drink' in v for v in out.values()), 'drink;', sum(k.startswith('s:') for k in out), 'states')
print(sorted(miss))
# hand fixes
out['DO']['food'] = ['La bandera (rice, beans and meat)']
for v in out.values():
    for f in ('food', 'drink'):
        if f in v: v[f] = [x.lstrip('| ').strip() for x in v[f] if x.strip(' |')]
        if f in v and not v[f]: del v[f]
out = {k: v for k, v in out.items() if v}
json.dump(out, open('/home/user/build/food/food.json', 'w'), ensure_ascii=False, indent=0)
