# Culture pages whose lead is one short sentence: add the first section's text
import json, re, urllib.request, urllib.parse
r = json.load(open('/home/user/build/culture/raw.json'))
UA = {'User-Agent': 'WorldMapTrainer-builder/1.0 (educational geography site)'}
for k, d in r.items():
    if not ('ultur' in d.get('title', '') and d.get('type') == 'standard' and len(d.get('extract', '')) <= 120 and k not in ('ES-CE', 'IC')): continue
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'exsectionformat': 'wiki', 'titles': d['title'], 'format': 'json', 'formatversion': 2})
    t = json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers=UA), timeout=30))['query']['pages'][0].get('extract', '')
    paras = [p.strip() for p in re.split(r'\n+', t) if p.strip() and not p.strip().startswith('=')]
    s = ''
    for p in paras:
        if len(s) > 400: break
        s = (s + '\n' + p).strip()
    if len(s) > 1000: s = s[:1000].rsplit('. ', 1)[0] + '.'
    d['extract'] = s; print(k, len(s), s[:120].replace('\n', ' / '))
json.dump(r, open('/home/user/build/culture/raw.json', 'w'), ensure_ascii=False)
