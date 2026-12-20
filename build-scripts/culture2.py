# Batch version: "Culture of X" intros + lead image via the action API (20 titles/request); fallback to the main article's Culture section
import json, re, time, sys, os, urllib.request, urllib.parse
W = json.load(open('/home/user/site/wiki.json'))
OUT = '/home/user/build/culture/culture.json'
out = json.load(open(OUT)) if os.path.exists(OUT) else {}
UA = {'User-Agent': 'geo-learning-site-builder/1.0 (educational map site build)'}
def api(**p):
    p.update(format='json', formatversion=2)
    url = 'https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode(p)
    for a in range(12):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40))
        except urllib.error.HTTPError as e: print('http', e.code, file=sys.stderr, flush=True); time.sleep(8 + 6 * a)
        except Exception as e: print('err', str(e)[:60], file=sys.stderr, flush=True); time.sleep(10)
BAD = re.compile(r'flag|map|coat|arms|logo|seal|emblem|locat|orthographic|chart|graph|diagram|\.svg|\.png$', re.I)
keys = [k for k in W if not k.startswith('w:') and k not in out]
todo_sec = []
for i in range(0, len(keys), 20):
    ks = keys[i:i+20]
    want = {k: 'Culture of ' + W[k]['title'] for k in ks}
    d = api(action='query', prop='extracts|pageimages', exintro=1, explaintext=1, exlimit=20, piprop='original', redirects=1, titles='|'.join(want.values()))
    q = d['query']
    norm = {x['from']: x['to'] for x in q.get('normalized', [])}
    red = {x['from']: x for x in q.get('redirects', [])}
    pages = {p['title']: p for p in q['pages']}
    for k, t in want.items():
        t2 = norm.get(t, t); r = red.get(t2)
        if r and r.get('tofragment'): todo_sec.append(k); continue
        p = pages.get(r['to'] if r else t2)
        if not p or p.get('missing') or 'ultur' not in p['title'] or len(p.get('extract', '')) < 120: todo_sec.append(k); continue
        e = {'title': p['title'], 'extract': '\n'.join(x for x in p['extract'].split('\n') if x.strip())}
        img = (p.get('original') or {}).get('source', '')
        if img and '/commons/' in img and not BAD.search(img.split('/')[-1]): e['img'] = img
        out[k] = e
        print(k, '|', e['title'], '|', 'img' if 'img' in e else '-', flush=True)
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=0)
    time.sleep(2)
print('culture-of articles', len(out), '; section fallback', len(todo_sec), flush=True)
for k in todo_sec:
    base = W[k]['title']
    d = api(action='query', prop='extracts', explaintext=1, redirects=1, titles=base)
    txt = d['query']['pages'][0].get('extract', '') + '\n== END ==\n'
    m = re.search(r'\n== (Culture|Culture and society|Society and culture|Arts and culture|Culture and arts|Culture and recreation|Arts and entertainment) ==\n(.*?)(?=\n== [^=])', txt, re.S)
    e = {}
    if m:
        body = re.sub(r'\n=+ .*? =+\n', '\n', '\n' + m.group(2))
        paras = [x.strip() for x in body.split('\n') if len(x.strip()) > 80]
        if paras: e = {'title': base + '#' + m.group(1).replace(' ', '_'), 'extract': '\n'.join(paras[:2])}
    out[k] = e
    print(k, '|', e.get('title', 'NONE'), flush=True)
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=0)
    time.sleep(1.5)
print('done', sum(1 for v in out.values() if v), 'texts', sum(1 for v in out.values() if v.get('img')), 'imgs', flush=True)
