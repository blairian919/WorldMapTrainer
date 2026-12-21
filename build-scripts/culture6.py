# Fallback: the "Culture" section of the place's main article
import json, re, time, urllib.request, urllib.parse
r = json.load(open('/home/user/build/culture/raw.json'))
W = json.load(open('/home/user/worldmaptrainer/wiki.json'))
UA = {'User-Agent': 'WorldMapTrainer-builder/1.0 (educational geography site)'}
def own(k, d):
    t = d.get('title', ''); n = W[k]['title'].split(' (')[0].replace('The ', '')
    return 'ultur' in t and d.get('type') == 'standard' and k not in ('ES-CE', 'IC')
def text(title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'exsectionformat': 'wiki', 'titles': title, 'redirects': 1, 'format': 'json', 'formatversion': 2})
    for a in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers=UA), timeout=30))['query']['pages'][0].get('extract', '')
        except Exception as e: print('err', e); time.sleep(10 + 10 * a)
    return ''
def clip(s, n=900):
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) <= n: return s
    cut = s[:n]; i = max(cut.rfind('. '), cut.rfind('." '))
    return cut[:i + 1] if i > 200 else cut.rsplit(' ', 1)[0] + '…'
sec = {}
for k, d in r.items():
    if own(k, d): continue
    full = text(W[k]['title']); time.sleep(0.5)
    parts = re.split(r'\n(==+) *([^=\n]+?) *==+\n', '\n' + full)
    # parts: [lead, lvl, head, body, lvl, head, body, ...]
    best = None
    for i in range(1, len(parts) - 2, 3):
        lvl, head, body = parts[i], parts[i + 1], parts[i + 2]
        if re.fullmatch(r'(Culture|Culture and society|Society and culture|Arts and culture|Culture and arts|Culture and recreation|Culture and the arts|Sport and culture)', head, re.I):
            body = body.strip()
            j = i
            while len(body) < 150 and j + 5 < len(parts) and len(parts[j + 3]) > len(lvl):  # thin: add subsections
                j += 3; body = (body + ' ' + parts[j + 2].strip()).strip()
            if len(body) > 150: best = (head, body); break
    if best:
        sec[k] = {'title': W[k]['title'] + ' § ' + best[0], 'page': W[k]['title'], 'extract': clip(best[1])}
        print(k, 'section', len(sec[k]['extract']))
    else: print(k, 'none')
json.dump(sec, open('/home/user/build/culture/sections.json', 'w'), ensure_ascii=False, indent=0)
