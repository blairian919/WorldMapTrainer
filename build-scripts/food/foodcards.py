import json, urllib.request, urllib.parse, time, sys, re, html
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site build)'}
def api(host, params):
    params.update(format='json', formatversion='2')
    url=f'https://{host}/w/api.php?'+urllib.parse.urlencode(params)
    for a in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60))
        except Exception as e: print('retry',e,file=sys.stderr); time.sleep(10*(a+1))
F=json.load(open('/tmp/repo/food.json'))
names=sorted({n for k,v in F.items() if not k.startswith('s:') for n in (v.get('food') or [])+(v.get('drink') or [])})
# display text -> link target, from the two list articles
tgt={}
for page in ['List of national dishes','List of national drinks']:
    wt=api('en.wikipedia.org',dict(action='parse',page=page,prop='wikitext'))['parse']['wikitext']
    wt=re.sub(r'<ref[^>]*/>','',wt); wt=re.sub(r'<ref[^>]*>.*?</ref>','',wt,flags=re.S)
    for m in re.finditer(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]',wt):
        disp=re.sub(r"'''?",'',(m.group(2) or m.group(1))).strip()
        if disp: tgt.setdefault(disp[0].upper()+disp[1:], m.group(1).strip())
titles={n:tgt.get(n,n) for n in names}
res={}
T=sorted(set(titles.values()))
for i in range(0,len(T),20):
    b=T[i:i+20]
    d=api('en.wikipedia.org',dict(action='query',titles='|'.join(b),redirects=1,prop='pageprops|extracts|description',ppprop='page_image_free|disambiguation',exintro=1,explaintext=1,exsentences=2,exlimit=20))
    q=d['query']; m={t:t for t in b}; frag={}
    for n in q.get('normalized',[]): m={k:(n['to'] if v==n['from'] else v) for k,v in m.items()}
    for r in q.get('redirects',[]):
        m={k:(r['to'] if v==r['from'] else v) for k,v in m.items()}
        if r.get('tofragment'): frag[r['to']]=r['tofragment']
    pages={p['title']:p for p in q['pages']}
    for t in b:
        p=pages.get(m[t])
        if not p or p.get('missing'): res[t]=None; continue
        pp=p.get('pageprops',{})
        res[t]={'title':p['title'],'img':pp.get('page_image_free'),'disamb':'disambiguation' in pp,'desc':p.get('description'),'ext':p.get('extract',''),'frag':frag.get(p['title'])}
    time.sleep(1)
imgs=sorted({v['img'] for v in res.values() if v and v['img']})
meta={}
for i in range(0,len(imgs),50):
    d=api('commons.wikimedia.org',dict(action='query',titles='|'.join('File:'+x for x in imgs[i:i+50]),prop='imageinfo',iiprop='extmetadata|url|size',iiurlwidth=480,iiextmetadatafilter='LicenseShortName|Artist|ImageDescription|ObjectName'))
    for p in d['query']['pages']:
        ii=(p.get('imageinfo') or [{}])[0]; em=ii.get('extmetadata',{})
        clean=lambda s: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s or ''))).strip()
        meta[p['title'][5:].replace(' ','_')]={'lic':em.get('LicenseShortName',{}).get('value'),'artist':clean(em.get('Artist',{}).get('value'))[:80],'desc':clean(em.get('ImageDescription',{}).get('value'))[:200],'thumb':ii.get('thumburl'),'w':ii.get('width'),'h':ii.get('height')}
    time.sleep(1)
json.dump({'titles':titles,'res':res,'meta':meta},open('/tmp/src/foodcards.json','w'),ensure_ascii=False,indent=0)
ok={n:res.get(t) for n,t in titles.items()}
print('names',len(names),'resolved',sum(1 for v in ok.values() if v),'disamb',sum(1 for v in ok.values() if v and v['disamb']),'img',sum(1 for v in ok.values() if v and v['img'] and not v['disamb']))
