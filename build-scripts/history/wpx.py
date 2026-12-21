import json, urllib.request, urllib.parse, time, sys, os
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site build)'}
def api(params):
    params.update(format='json', formatversion='2')
    url='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(params)
    for a in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60))
        except Exception as e: print('retry',e,file=sys.stderr); time.sleep(10*(a+1))
W=json.load(open('/tmp/src/wp.json'))
OUT='/tmp/src/wpx.json'
X=json.load(open(OUT)) if os.path.exists(OUT) else {}
# leads of History-of / Culture-of articles
leads=sorted({t for v in W.values() for t in (v['hist'],v['cult']) if t and t!=v['title']} - set(X))
for i in range(0,len(leads),20):
    b=leads[i:i+20]
    d=api(dict(action='query',titles='|'.join(b),prop='extracts|revisions',rvprop='ids',exintro=1,explaintext=1,exlimit=20))
    for p in d['query']['pages']:
        X[p['title']]={'lead':p.get('extract',''),'rev':(p.get('revisions') or [{}])[0].get('revid')}
    json.dump(X,open(OUT,'w'))
    time.sleep(1)
# full text of main articles (for History / Culture sections and fallback)
mains=sorted({v['title'] for v in W.values()} - set(X))
for t in mains:
    d=api(dict(action='query',titles=t,prop='extracts|revisions',rvprop='ids',explaintext=1,exsectionformat='wiki',redirects=1))
    p=d['query']['pages'][0]
    X[t]={'full':p.get('extract',''),'rev':(p.get('revisions') or [{}])[0].get('revid')}
    json.dump(X,open(OUT,'w'))
    time.sleep(0.5)
print(len(X))
