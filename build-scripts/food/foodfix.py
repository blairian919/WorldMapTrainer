import json, urllib.request, urllib.parse, time, sys, re, html
exec(open('/tmp/src/foodcards.py').read().split("F=json.load")[0])  # api()
D=json.load(open('/tmp/src/foodcards.json')); T=D['titles']; R=D['res']
FOOD=re.compile(r'dish|food|drink|beverage|cuisine|soup|stew|bread|cake|pastry|dessert|sauce|cheese|meat|fish|rice|noodle|dumpling|wine|beer|spirit|liquor|liqueur|brandy|rum|vodka|whisk|tea\b|coffee|juice|porridge|salad|sausage|pie\b|snack|cocktail|condiment|curry|pudding|biscuit|cookie|confection|soda|milk|yogurt|kebab|flatbread|pancake|sandwich|seafood|ham\b|steak|alcohol|ferment|brew|lager|ale\b|pilaf|plov|falafel|lemonade|kava|mead|cider|stuffed|fried|baked|grilled|roast|sweet',re.I)
def isfood(v): return v and not v['disamb'] and not v.get('frag') and FOOD.search((v.get('desc') or '')+' '+v['ext'][:300])
bad=[n for n,t in T.items() if not isfood(R.get(t))]
print('to fix',len(bad))
fix={}
for n in bad:
    base=re.sub(r'\s*\(.*?\)','',n).split('/')[0].strip()
    base=re.sub(r'^(A |Primarily )','',base)
    cands=[f'{base} (food)',f'{base} (dish)',f'{base} (drink)',f'{base} (beverage)',f'{base} (beer)',f'{base} (bread)',f'{base} (vodka)',f'{base} (wine)',f'{base} (soup)',base]
    d=api('en.wikipedia.org',dict(action='query',titles='|'.join(cands),redirects=1,prop='pageprops|extracts|description',ppprop='page_image_free|disambiguation',exintro=1,explaintext=1,exsentences=2,exlimit=20))
    q=d['query']; m={t:t for t in cands}; frag={}
    for x in q.get('normalized',[]): m={k:(x['to'] if v==x['from'] else v) for k,v in m.items()}
    for r in q.get('redirects',[]):
        m={k:(r['to'] if v==r['from'] else v) for k,v in m.items()}
        if r.get('tofragment'): frag[r['to']]=r['tofragment']
    pages={p['title']:p for p in q['pages']}
    got=None
    for c in cands:
        p=pages.get(m[c])
        if not p or p.get('missing'): continue
        pp=p.get('pageprops',{}); v={'title':p['title'],'img':pp.get('page_image_free'),'disamb':'disambiguation' in pp,'desc':p.get('description'),'ext':p.get('extract',''),'frag':frag.get(p['title'])}
        if isfood(v): got=v; break
    if not got:
        s=api('en.wikipedia.org',dict(action='query',list='search',srsearch=base+' food OR dish OR drink',srlimit=3))['query']['search']
        for h in s:
            if base.split()[0].lower()[:4] in h['title'].lower():
                d=api('en.wikipedia.org',dict(action='query',titles=h['title'],prop='pageprops|extracts|description',ppprop='page_image_free|disambiguation',exintro=1,explaintext=1,exsentences=2))
                p=d['query']['pages'][0]; pp=p.get('pageprops',{})
                v={'title':p['title'],'img':pp.get('page_image_free'),'disamb':'disambiguation' in pp,'desc':p.get('description'),'ext':p.get('extract',''),'frag':None,'via':'search'}
                if isfood(v): got=v; break
    fix[n]=got
    print(n,'->',got and (got['title'],got.get('desc'),got.get('via')))
    time.sleep(0.5)
json.dump(fix,open('/tmp/src/foodfix.json','w'),ensure_ascii=False,indent=0)
