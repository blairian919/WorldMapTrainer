import json, re, os, sys, time, hashlib, urllib.request, urllib.parse, html
exec(open('st_food.py').read().split("F=json.load")[0])
D=json.load(open('stfood.json')); T=D['titles']; R=D['res']; M=D['meta']
FIX={'Smith Island Cake (dessert)':'Smith Island cake','Buckeye (nut)':'Aesculus glabra','Baked beans (bean)':'Baked beans'}
DROP=['Boston cream doughnut','Brandy old fashioned','District of Columbia','Maple (flavor)','Mayhaw jelly (jellies)','Peach pie (dessert)','Tupelo honey','Water','Baked (bean)']
for n in DROP: T.pop(n,None)
T.update(FIX)
need=[t for t in FIX.values() if t not in R]
q=api('en.wikipedia.org',dict(action='query',titles='|'.join(need),redirects=1,prop='pageprops|extracts|description',ppprop='page_image_free|disambiguation',exintro=1,explaintext=1,exsentences=3,exlimit=20))['query']
for p in q['pages']:
    pp=p.get('pageprops',{}); R[p['title']]={'title':p['title'],'img':pp.get('page_image_free'),'disamb':'disambiguation' in pp,'desc':p.get('description'),'ext':p.get('extract',''),'frag':None}
imgs=[R[t]['img'] for t in need if R.get(t) and R[t]['img'] and R[t]['img'] not in M]
if imgs:
    d=api('commons.wikimedia.org',dict(action='query',titles='|'.join('File:'+x for x in imgs),prop='imageinfo',iiprop='extmetadata',iiextmetadatafilter='LicenseShortName|Artist'))
    for p in d['query']['pages']:
        em=(p.get('imageinfo') or [{}])[0].get('extmetadata',{}); cl=lambda s: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s or ''))).strip()
        M[p['title'][5:].replace(' ','_')]={'lic':em.get('LicenseShortName',{}).get('value'),'artist':cl(em.get('Artist',{}).get('value'))[:80],'file':p['title'][5:]}
for f in imgs:
    f=f.replace(' ','_'); h=hashlib.md5(f.encode()).hexdigest(); qf=urllib.parse.quote(f); p='/tmp/src/stfimg/'+h[:12]+'.jpg'
    for u in [f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{qf}/960px-{qf}', f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{qf}']:
        try: open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()); break
        except Exception as e: print('miss',f,e,file=sys.stderr)
json.dump({'titles':T,'res':R,'meta':M},open('stfood2.json','w'),ensure_ascii=False,indent=0)
print({t:(R.get(t) or {}).get('img') for t in FIX.values()})
