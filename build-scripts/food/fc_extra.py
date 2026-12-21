import json, urllib.request, urllib.parse, time, re, html, hashlib, os
exec(open('/tmp/src/foodcards.py').read().split("F=json.load")[0])  # api()
F=json.load(open('/tmp/src/foodfinal.json'))
new=['Adobo (Filipino dish)','Tea']
d=api('en.wikipedia.org',dict(action='query',titles='|'.join(new),redirects=1,prop='pageprops|extracts|description',ppprop='page_image_free',exintro=1,explaintext=1,exsentences=2,exlimit=20))
for p in d['query']['pages']:
    F['info'][p['title']]={'title':p['title'],'img':p.get('pageprops',{}).get('page_image_free'),'ext':p.get('extract',''),'desc':p.get('description')}
    print(p['title'], F['info'][p['title']]['img'], F['info'][p['title']]['ext'][:200])
imgs=[F['info'][t]['img'] for t in new if F['info'][t]['img'] and F['info'][t]['img'] not in F['meta']]
if imgs:
    d=api('commons.wikimedia.org',dict(action='query',titles='|'.join('File:'+x for x in imgs),prop='imageinfo',iiprop='extmetadata|url',iiurlwidth=640,iiextmetadatafilter='LicenseShortName|Artist|ImageDescription'))
    cl=lambda s: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s or ''))).strip()
    for p in d['query']['pages']:
        ii=(p.get('imageinfo') or [{}])[0]; em=ii.get('extmetadata',{})
        F['meta'][p['title'][5:].replace(' ','_')]={'lic':em.get('LicenseShortName',{}).get('value'),'artist':cl(em.get('Artist',{}).get('value'))[:80],'idesc':cl(em.get('ImageDescription',{}).get('value'))[:160],'thumb':ii.get('thumburl'),'file':p['title'][5:]}
for f in imgs:
    fn=f.replace(' ','_'); h=hashlib.md5(fn.encode()).hexdigest()
    out='/tmp/src/fimg/'+hashlib.md5(f.encode()).hexdigest()[:12]+'.jpg'
    for url in [f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{urllib.parse.quote(fn)}/640px-{urllib.parse.quote(fn)}', f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(fn)}']:
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read(); open(out,'wb').write(r); print('got',f,len(r)); break
        except Exception as e: print('fail',url,e)
json.dump(F,open('/tmp/src/foodfinal2.json','w'),ensure_ascii=False,indent=0)
