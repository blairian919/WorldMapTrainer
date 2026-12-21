# "Culture of X" summary + lead image via REST summary (authed via proxy token)
import json, re, time, sys, os, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
W = json.load(open('/home/user/worldmaptrainer/wiki.json'))
OUT = '/home/user/build/culture/raw.json'
out = json.load(open(OUT)) if os.path.exists(OUT) else {}
UA = {'User-Agent': 'WorldMapTrainer-builder/1.0 (educational geography site)'}
def get(t):
    url = 'https://en.wikipedia.org/api/rest_v1/page/summary/' + urllib.parse.quote(t.replace(' ', '_'), safe='') + '?redirect=true'
    for a in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            print('http', e.code, t, file=sys.stderr, flush=True); time.sleep(10 + 20 * a)
        except Exception as e: print('err', str(e)[:60], file=sys.stderr, flush=True); time.sleep(5)
    return False
def one(k):
    t = W[k]['title']
    d = get('Culture of ' + t)
    if d is False: return k, None
    if d is None and '(' in t: d = get('Culture of ' + t.split(' (')[0])
    return k, d
keys = [k for k in W if not k.startswith('w:') and k not in out]
with ThreadPoolExecutor(3) as ex:
    for k, d in ex.map(one, keys):
        if d is None and k not in out: out[k] = {'_missing': True}
        if d: out[k] = d
        print(k, (d or {}).get('title', 'NONE'), flush=True)
json.dump(out, open(OUT, 'w'), ensure_ascii=False)
