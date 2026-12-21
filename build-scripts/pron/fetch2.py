import json, urllib.request, urllib.parse, time, sys, re
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site)'}
def api(params):
    params={**params,'format':'json','formatversion':'2'}
    u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(params)
    for t in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60) as r: return json.load(r)
        except Exception as e:
            print('retry',e,file=sys.stderr); time.sleep(4*(t+1))
    raise SystemExit('fail')
OUT='/tmp/pron/lead.json'
try: L=json.load(open(OUT))
except: L={}
def fetch(titles):
    todo=[t for t in dict.fromkeys(titles) if t and t not in L]
    for i in range(0,len(todo),40):
        ch=todo[i:i+40]
        d=api({'action':'query','titles':'|'.join(ch),'prop':'revisions','rvprop':'content|ids','rvslots':'main','rvsection':0,'redirects':1})
        q=d['query']; m={}
        for x in q.get('normalized',[])+q.get('redirects',[]): m[x['from']]=x['to']
        pages={p['title']:p for p in q['pages']}
        for t in ch:
            tt=t
            while tt in m: tt=m[tt]
            p=pages.get(tt)
            if not p or p.get('missing') or not p.get('revisions'): L[t]=None; continue
            r=p['revisions'][0]
            L[t]={'title':tt,'rev':r.get('revid'),'text':r['slots']['main']['content']}
        json.dump(L,open(OUT,'w'),ensure_ascii=False)
        time.sleep(0.3)
R='/tmp/repo/'
w=json.load(open(R+'wiki.json')); C=json.load(open(R+'countries.json')); S=json.load(open(R+'states.json'))
FC=json.load(open(R+'foodcards.json'))
pt={k:v['title'] for k,v in w.items() if not k.startswith('w:') and v and v.get('title')}
fetch(list(pt.values()))
fetch([c['a'] for c in FC.values() if c.get('a')])
# capitals from infobox
capmap={}
for k,c in C.items():
    t=pt.get(k); lt=(L.get(t) or {}).get('text','') if t else ''
    m=re.search(r'\|\s*capital\s*=(.*?)\n\s*\|\s*(?!\s*\}\})', lt, re.S)
    field=m.group(1) if m else ''
    links=re.findall(r'\[\[([^\]|#]+)(?:\|([^\]]+))?\]\]', field)
    for name in c.get('capital') or []:
        hit=None
        for a,b in links:
            base=a.split(',')[0].split(' (')[0].strip()
            if name in (a.strip(),(b or '').strip(),base) or name.lower()==base.lower(): hit=a.strip();break
        capmap[f'{k}|{name}']=hit
for k,s in S.items(): capmap[f's:{k}|{s["capital"]}']=f'{s["capital"]}, {s["name"]}'
miss=[k for k,v in capmap.items() if not v]
print('capitals',len(capmap),'unmatched',len(miss),miss)
json.dump(capmap,open('/tmp/pron/capmap.json','w'),ensure_ascii=False,indent=0)
fetch([v for v in capmap.values() if v])
print('leads',len(L),'none',[t for t,v in L.items() if not v])
