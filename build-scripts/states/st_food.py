# Wikipedia articles + Commons photos for official US state foods and drinks (for food cards)
import json, urllib.request, urllib.parse, time, sys, re, html, os, hashlib
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site build)'}
def api(host, params):
    params.update(format='json', formatversion='2')
    url=f'https://{host}/w/api.php?'+urllib.parse.urlencode(params)
    for a in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60))
        except Exception as e: print('retry',e,file=sys.stderr); time.sleep(10*(a+1))
F=json.load(open('/tmp/repo/food.json')); FC=json.load(open('/tmp/repo/foodcards.json'))
names=sorted({n for k,v in F.items() if k.startswith('s:') for n in (v.get('food') or [])+(v.get('drink') or [])} - set(FC))
tgt={}
for page in ['List of U.S. state foods','List of U.S. state beverages']:
    wt=api('en.wikipedia.org',dict(action='parse',page=page,prop='wikitext'))['parse']['wikitext']
    wt=re.sub(r'<ref[^>]*/>','',wt); wt=re.sub(r'<ref[^>]*>.*?</ref>','',wt,flags=re.S)
    for m in re.finditer(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]',wt):
        if m.group(1).startswith(('File:','Image:')): continue
        disp=re.sub(r"'''?",'',(m.group(2) or m.group(1))).strip()
        if disp: tgt.setdefault(disp[0].upper()+disp[1:], m.group(1).strip())
def label(n): return re.sub(r'\s*\([^()]*\)$','',n).strip()
titles={n:tgt.get(label(n),label(n)) for n in names}
res={}
T=sorted(set(titles.values()))
for i in range(0,len(T),20):
    b=T[i:i+20]
    q=api('en.wikipedia.org',dict(action='query',titles='|'.join(b),redirects=1,prop='pageprops|extracts|description',ppprop='page_image_free|disambiguation',exintro=1,explaintext=1,exsentences=3,exlimit=20))['query']
    m={t:t for t in b}; frag={}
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
imgs=sorted({v['img'] for v in res.values() if v and v['img'] and not v['disamb']})
meta={}
for i in range(0,len(imgs),50):
    d=api('commons.wikimedia.org',dict(action='query',titles='|'.join('File:'+x for x in imgs[i:i+50]),prop='imageinfo',iiprop='extmetadata|url|size',iiurlwidth=640,iiextmetadatafilter='LicenseShortName|Artist'))
    for p in d['query']['pages']:
        ii=(p.get('imageinfo') or [{}])[0]; em=ii.get('extmetadata',{})
        cl=lambda s: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s or ''))).strip()
        meta[p['title'][5:].replace(' ','_')]={'lic':em.get('LicenseShortName',{}).get('value'),'artist':cl(em.get('Artist',{}).get('value'))[:80],'thumb':ii.get('thumburl'),'file':p['title'][5:]}
    time.sleep(1)
json.dump({'titles':titles,'res':res,'meta':meta},open('/tmp/src/states/stfood.json','w'),ensure_ascii=False,indent=0)
os.makedirs('/tmp/src/stfimg',exist_ok=True)
def urls(f):
    f=f.replace(' ','_'); h=hashlib.md5(f.encode()).hexdigest(); q=urllib.parse.quote(f)
    base='https://upload.wikimedia.org/wikipedia/commons'
    ext='.png' if f.lower().endswith(('.svg','.tif','.tiff')) else ''
    return [f'{base}/thumb/{h[0]}/{h[:2]}/{q}/960px-{q}{ext}', f'{base}/{h[0]}/{h[:2]}/{q}']
for f,mm in meta.items():
    p='/tmp/src/stfimg/'+hashlib.md5(f.encode()).hexdigest()[:12]+'.jpg'
    if os.path.exists(p) and os.path.getsize(p)>1000: continue
    for u in urls(mm['file']):
        try: open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()); break
        except Exception as e: print('miss',f,u[-30:],e,file=sys.stderr)
    time.sleep(0.3)
json.dump({'titles':titles,'res':res,'meta':meta},open('/tmp/src/states/stfood.json','w'),ensure_ascii=False,indent=0)
ok={n:res.get(t) for n,t in titles.items()}
print('names',len(names),'resolved',sum(1 for v in ok.values() if v),'disamb',[n for n,v in ok.items() if v and v['disamb']],'missing',[n for n,v in ok.items() if not v],'img',sum(1 for v in ok.values() if v and v['img'] and not v['disamb']))
