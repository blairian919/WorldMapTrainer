import json, urllib.request, urllib.parse, time, sys, re, html
exec(open('/tmp/src/foodcards.py').read().split("F=json.load")[0])  # api()
D=json.load(open('/tmp/src/foodcards.json')); T=D['titles']; R=D['res']; X=json.load(open('/tmp/src/foodfix.json'))
F=json.load(open('/tmp/repo/food.json'))
FOOD=re.compile(r'dish|food|drink|beverage|cuisine|soup|stew|bread|cake|pastry|dessert|sauce|cheese|meat|fish|rice|noodle|dumpling|wine|beer|spirit|liquor|liqueur|brandy|rum|vodka|whisk|tea\b|coffee|juice|porridge|salad|sausage|pie\b|snack|cocktail|condiment|curry|pudding|biscuit|cookie|confection|soda|milk|yogurt|kebab|flatbread|pancake|sandwich|seafood|ham\b|steak|alcohol|ferment|brew|lager|ale\b|pilaf|plov|falafel|lemonade|kava|mead|cider|stuffed|fried|baked|grilled|roast|sweet|maize|corn|breakfast|barbecue|bean',re.I)
title={}
for n,t in T.items():
    v=R.get(t)
    if v and not v['disamb'] and not v.get('frag') and FOOD.search((v.get('desc') or '')+' '+v['ext'][:300]): title[n]=v['title']
accept_orig={'Asado':'Asado','Butter':'Butter','Cassava':'Cassava','Dal':'Dal','Escargot':'Snails as food','Fry-up':'Full breakfast','Githeri':'Githeri','Matooke':'Matoke','Mieliepap':'Ugali','Nshima':'Ugali','Sadza':'Ugali','Ugali':'Ugali','Mussels':'Mussel','Pulaka':'Pulaka','Vanilla':'Vanilla','Beans':'Bean','Lobster':'Lobster'}
accept_fix=['A palm wine','Ara','Barbagiuan','Brik/bric','Chivito','Dosa','Doubles','Finlandia','Griot','Indomie instant noodles','Jota','Karađorđeva steak','Kokoda','Lamb','Larb/laap','Mole poblano','Pepperpot','Pom','Presidente','Puri','Sarma','Sarmale','Soto','Spam','Stuffat tal-fenek','Torta tre monti','Primarily Vietnamese iced coffee','Zürcher geschnetzeltes']
manual={'Poulet yassa':'Yassa (food)','Poulet moambé':'Moambe','Poulet à la moambé':'Moambe','Osh palov':'Pilaf','Trachanás':'Tarhana','Funji':'Funge','Atcheke':'Acheke','Machboos Laham':'Kabsa','Dhido':'Dhindo','Meorav Yerushalmi':'Jerusalem mixed grill','Airag':'Kumis','Taʿamiya':'Falafel','Iraqi kebab':'Kebab'}
for n,t in accept_orig.items(): title[n]=t
for n in accept_fix:
    if X.get(n): title[n]=X[n]['title']
title['Sarmale']='Stuffed leaves'; title['Sarma']='Stuffed leaves'
title.update(manual)
for n in ['Fijian','Kim Jong-un','There','Arag','Kabisa','Regab','Poyo','Paštika','Boule','Mountain chicken','Crack conch']: title.pop(n,None)
# fetch lead + image for all chosen titles
TT=sorted(set(title.values())); info={}
for i in range(0,len(TT),20):
    b=TT[i:i+20]
    d=api('en.wikipedia.org',dict(action='query',titles='|'.join(b),redirects=1,prop='pageprops|extracts|description',ppprop='page_image_free',exintro=1,explaintext=1,exsentences=2,exlimit=20))
    q=d['query']; m={t:t for t in b}
    for x in q.get('normalized',[]): m={k:(x['to'] if v==x['from'] else v) for k,v in m.items()}
    for r in q.get('redirects',[]): m={k:(r['to'] if v==r['from'] else v) for k,v in m.items()}
    pages={p['title']:p for p in q['pages']}
    for t in b:
        p=pages.get(m[t])
        if p and not p.get('missing'): info[t]={'title':p['title'],'img':p.get('pageprops',{}).get('page_image_free'),'ext':p.get('extract',''),'desc':p.get('description')}
    time.sleep(1)
imgs=sorted({v['img'] for v in info.values() if v['img']}); meta={}
for i in range(0,len(imgs),50):
    d=api('commons.wikimedia.org',dict(action='query',titles='|'.join('File:'+x for x in imgs[i:i+50]),prop='imageinfo',iiprop='extmetadata|url',iiurlwidth=640,iiextmetadatafilter='LicenseShortName|Artist|ImageDescription'))
    for p in d['query']['pages']:
        ii=(p.get('imageinfo') or [{}])[0]; em=ii.get('extmetadata',{})
        cl=lambda s: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s or ''))).strip()
        meta[p['title'][5:].replace(' ','_')]={'lic':em.get('LicenseShortName',{}).get('value'),'artist':cl(em.get('Artist',{}).get('value'))[:80],'idesc':cl(em.get('ImageDescription',{}).get('value'))[:160],'thumb':ii.get('thumburl'),'file':p['title'][5:]}
    time.sleep(1)
json.dump({'title':title,'info':info,'meta':meta},open('/tmp/src/foodfinal.json','w'),ensure_ascii=False,indent=0)
print('names with article',len(title),'articles',len(info),'images',len(meta))
