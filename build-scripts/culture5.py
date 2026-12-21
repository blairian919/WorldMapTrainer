# Retry "Culture of the X" variants for places with no culture page
import json, sys, urllib.request, urllib.parse, time
sys.path.insert(0, '/home/user/build/scripts')
r = json.load(open('/home/user/build/culture/raw.json'))
W = json.load(open('/home/user/worldmaptrainer/wiki.json'))
UA = {'User-Agent': 'WorldMapTrainer-builder/1.0 (educational geography site)'}
def get(t):
    url = 'https://en.wikipedia.org/api/rest_v1/page/summary/' + urllib.parse.quote(t.replace(' ', '_'), safe='') + '?redirect=true'
    for a in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(10 + 10 * a)
    return None
ALT = {'IE': ['Culture of Ireland'], 'CG': ['Culture of the Republic of the Congo'], 'ES-CE': []}
for k, d in r.items():
    if 'ultur' in d.get('title', '') and k != 'ES-CE': continue
    t = W[k]['title'].split(' (')[0]
    if t.startswith('The '): t = t[4:]
    for c in ALT.get(k, ['Culture of the ' + t, t + ' culture']):
        x = get(c)
        if x and 'ultur' in x.get('title', '') and x.get('type') == 'standard':
            r[k] = x; print(k, '->', x['title']); break
json.dump(r, open('/home/user/build/culture/raw.json', 'w'), ensure_ascii=False)
