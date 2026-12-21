# Wikipedia text for US state history, culture and cuisine paragraphs
import json, urllib.request, urllib.parse, time, sys, os, re
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site build)'}
def api(params):
    params.update(format='json', formatversion='2')
    url='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(params)
    for a in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60))
        except Exception as e: print('retry',e,file=sys.stderr); time.sleep(10*(a+1))
Wk=json.load(open('/tmp/repo/wiki.json')); S=json.load(open('/tmp/repo/states.json'))
OUT='/tmp/src/states/stx.json'
X=json.load(open(OUT)) if os.path.exists(OUT) else {}
def resolve(titles):
    found={}
    for i in range(0,len(titles),40):
        b=titles[i:i+40]
        q=api(dict(action='query',titles='|'.join(b),redirects=1,prop='pageprops',ppprop='disambiguation'))['query']
        m={t:t for t in b}
        for n in q.get('normalized',[]): m={k:(n['to'] if v==n['from'] else v) for k,v in m.items()}
        frag={}
        for r in q.get('redirects',[]):
            m={k:(r['to'] if v==r['from'] else v) for k,v in m.items()}
            if r.get('tofragment'): frag[r['to']]=r['tofragment']
        pages={p['title']:p for p in q['pages']}
        for t in b:
            p=pages.get(m[t])
            if p and not p.get('missing') and 'disambiguation' not in p.get('pageprops',{}) and m[t] not in frag: found[t]=m[t]
        time.sleep(0.5)
    return found
cand={}
for k in S:
    T=Wk['s:'+k]['title']; n=S[k]['name']
    cand[k]={'main':T,'hist':[f'History of {T}',f'History of {n}'],'cult':[f'Culture of {T}',f'Culture of {n}'],'cuis':[f'Cuisine of {T}',f'Cuisine of {n}',f'{n} cuisine']}
allt=sorted({t for c in cand.values() for kind in ('hist','cult','cuis') for t in c[kind]})
F=resolve(allt)
# cuisine: also search titles with "cuisine" + the state name
for k,c in cand.items():
    n=S[k]['name']
    if any(t in F for t in c['cuis']): continue
    r=api(dict(action='query',list='search',srsearch=f'intitle:cuisine "{n}"',srlimit=8,srnamespace=0))['query']['search']
    for h in r:
        t=h['title']
        if re.search(r'\bcuisine\b',t,re.I) and n.lower() in t.lower() and not re.search(r'\b(list|restaurant)',t,re.I) and not (n in ('Washington','Virginia','Georgia','Kansas') and re.search(r'West Virginia|Washington, D\.C\.|Georgian|Arkansas',t)):
            c['cuis'].append(t); F[t]=t; break
    time.sleep(0.5)
pick={}
for k,c in cand.items():
    pick[k]={'main':c['main']}
    for kind in ('hist','cult','cuis'):
        t=next((F[t] for t in c[kind] if t in F),None)
        if t and t!=c['main']: pick[k][kind]=t
need=sorted({t for v in pick.values() for t in v.values()}-set(X))
for t in need:
    d=api(dict(action='query',titles=t,prop='extracts|revisions|pageprops',rvprop='ids',explaintext=1,exsectionformat='wiki',redirects=1))
    p=d['query']['pages'][0]
    X[t]={'full':p.get('extract',''),'rev':(p.get('revisions') or [{}])[0].get('revid'),'qid':p.get('pageprops',{}).get('wikibase_item')}
    json.dump(X,open(OUT,'w'))
    time.sleep(0.5)
json.dump(pick,open('/tmp/src/states/stpick.json','w'),indent=0)
print('hist',sum('hist' in v for v in pick.values()),'cult',sum('cult' in v for v in pick.values()),'cuis',sum('cuis' in v for v in pick.values()),'texts',len(X))
print({k:v.get('cuis') for k,v in pick.items() if v.get('cuis')})
