import json, urllib.request, urllib.parse, time, sys
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site build)'}
def api(host, params):
    params.update(format='json', formatversion='2')
    url=f'https://{host}/w/api.php?'+urllib.parse.urlencode(params)
    for a in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60))
        except Exception as e: print('retry',e,file=sys.stderr); time.sleep(10*(a+1))
W=json.load(open('/tmp/repo/wiki.json'))
keys=[k for k in W if not k.startswith(('w:','s:'))]
def resolve(titles):
    res={}
    for i in range(0,len(titles),50):
        b=titles[i:i+50]
        d=api('en.wikipedia.org',dict(action='query',titles='|'.join(b),redirects=1,prop='pageprops',ppprop='wikibase_item'))
        q=d['query']; m={t:t for t in b}
        for n in q.get('normalized',[]): m={k:(n['to'] if v==n['from'] else v) for k,v in m.items()}
        for r in q.get('redirects',[]): m={k:(r['to'] if v==r['from'] else v) for k,v in m.items()}
        pages={p['title']:p for p in q['pages']}
        for t in b:
            p=pages.get(m[t])
            res[t]=None if (not p or p.get('missing')) else (p['title'],p.get('pageprops',{}).get('wikibase_item'))
        time.sleep(1)
    return res
base={k:W[k]['title'] for k in keys}
r0=resolve(list(set(base.values())))
def nm(t): return t.split(' (')[0]
hist=resolve(list({'History of '+nm(t) for t in base.values()}))
cult=resolve(list({'Culture of '+nm(t) for t in base.values()}))
# also "History of the X" variants for misses
alt=resolve(list({'History of the '+nm(t) for t in base.values()}|{'Culture of the '+nm(t) for t in base.values()}))
out={}
for k,t in base.items():
    h=hist['History of '+nm(t)] or alt['History of the '+nm(t)]
    c=cult['Culture of '+nm(t)] or alt['Culture of the '+nm(t)]
    out[k]=dict(title=t,qid=(r0[t] or (None,None))[1],hist=h and h[0],cult=c and c[0])
# drop false positives where History redirect goes back to main article (still a valid section usually)
qids=[v['qid'] for v in out.values() if v['qid']]
bq={}
for i in range(0,len(qids),50):
    d=api('www.wikidata.org',dict(action='wbgetentities',ids='|'.join(qids[i:i+50]),props='claims'))
    for q,e in d['entities'].items():
        cl=e.get('claims',{})
        def g(p): 
            v=cl.get(p); 
            return v[0]['mainsnak'].get('datavalue',{}).get('value') if v else None
        bq[q]=dict(brit=g('P1417'),loc=g('P244'),wv=None)
    time.sleep(1)
for v in out.values(): v.update(bq.get(v['qid'],{}))
json.dump(out,open('/tmp/src/wp.json','w'),indent=0,ensure_ascii=False)
print(len(out), sum(1 for v in out.values() if v['hist']), sum(1 for v in out.values() if v['cult']), sum(1 for v in out.values() if v.get('brit')))
