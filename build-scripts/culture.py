# Find a culture text + lead photo for each country/territory and US state; writes /home/user/build/culture/culture.json
import json, re, time, sys, os, urllib.request, urllib.parse
W = json.load(open('/home/user/site/wiki.json'))
OUT = '/home/user/build/culture/culture.json'
out = json.load(open(OUT)) if os.path.exists(OUT) else {}
UA = {'User-Agent': 'geo-learning-site-builder/1.0 (educational map site build)'}
def get(url):
    for a in range(10):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            print('http', e.code, file=sys.stderr); time.sleep(10 + 5 * a)
        except Exception as e:
            print('err', str(e)[:60], file=sys.stderr); time.sleep(10)
    return None
def summary(t):
    return get('https://en.wikipedia.org/api/rest_v1/page/summary/' + urllib.parse.quote(t.replace(' ', '_'), safe='') + '?redirect=true')
def section(t):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1, 'titles': t, 'format': 'json', 'formatversion': 2})
    d = get('https://en.wikipedia.org/w/api.php?' + q)
    if not d: return None
    txt = d['query']['pages'][0].get('extract', '')
    m = re.search(r'\n== (Culture|Culture and society|Society and culture|Arts and culture|Culture and arts) ==\n(.*?)(?=\n== [^=])', txt, re.S)
    if not m: return None
    body = re.sub(r'\n=== .*? ===\n', '\n', m.group(2)).strip()
    paras = [p.strip() for p in body.split('\n') if len(p.strip()) > 80]
    return '\n'.join(paras[:2]) if paras else None
BAD = re.compile(r'flag|map|coat|arms|logo|seal|emblem|locat|orthographic|chart|graph|diagram|\.svg', re.I)
keys = [k for k in W if not k.startswith('w:')]
for i, k in enumerate(keys):
    if k in out: continue
    base = W[k]['title']
    e = {}
    d = summary('Culture of ' + base)
    if d and d.get('type') == 'standard' and 'ultur' in d.get('title', '') and len(d.get('extract', '')) > 120:
        e = {'title': d['title'], 'extract': d['extract']}
        th = (d.get('originalimage') or d.get('thumbnail') or {}).get('source', '')
        if th and '/commons/' in th and not BAD.search(th.split('/')[-1]): e['img'] = th
    else:
        s = section(base)
        if s: e = {'title': base + '#Culture', 'extract': s}
    out[k] = e
    print(k, base, '|', e.get('title'), '|', 'img' if e.get('img') else '-', flush=True)
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=0)
    time.sleep(1.2)
print('done', sum(1 for v in out.values() if v), 'texts', sum(1 for v in out.values() if v.get('img')), 'imgs')
