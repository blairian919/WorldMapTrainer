# REST-only: "Culture of X" summary + lead image (the action API is rate-limited from this network)
import json, re, time, sys, os, urllib.request, urllib.parse
W = json.load(open('/home/user/site/wiki.json'))
OUT = '/home/user/build/culture/culture.json'
out = json.load(open(OUT)) if os.path.exists(OUT) else {}
UA = {'User-Agent': 'geo-learning-site-builder/1.0 (educational map site build)'}
def get(t):
    url = 'https://en.wikipedia.org/api/rest_v1/page/summary/' + urllib.parse.quote(t.replace(' ', '_'), safe='') + '?redirect=true'
    for a in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            print('http', e.code, t, file=sys.stderr, flush=True); time.sleep(30 + 30 * a)
        except Exception as e: print('err', str(e)[:60], file=sys.stderr, flush=True); time.sleep(10)
    return False
BAD = re.compile(r'flag|map|coat|arms|logo|seal|emblem|locat|orthographic|chart|graph|diagram|\.svg', re.I)
keys = [k for k in W if not k.startswith('w:') and k not in out]
for k in keys:
    base = W[k]['title']
    if k.startswith('s:'): base = W[k]['title']
    d = get('Culture of ' + base)
    if d is False: print(k, 'FAIL', flush=True); time.sleep(60); continue
    if not d and base.startswith('United States') is False and k.startswith('s:'): d = None
    e = {}
    if d and d.get('type') == 'standard' and 'ultur' in d.get('title', '') and len(d.get('extract', '')) > 120:
        e = {'title': d['title'], 'extract': d['extract']}
        th = (d.get('originalimage') or {}).get('source', '') or (d.get('thumbnail') or {}).get('source', '')
        if th and '/commons/' in th and not BAD.search(th.split('/')[-1]): e['img'] = th
    out[k] = e
    print(k, base, '|', e.get('title', 'NONE'), '|', 'img' if e.get('img') else '-', flush=True)
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=0)
    time.sleep(4)
print('done', sum(1 for v in out.values() if v), 'texts', sum(1 for v in out.values() if v.get('img')), 'imgs', flush=True)
