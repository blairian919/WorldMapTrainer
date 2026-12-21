import json, re, hashlib, os, collections
from PIL import Image
F=json.load(open('/tmp/src/foodfinal2.json')); T=dict(F['title']); INFO=F['info']; META=F['meta']
R=json.load(open('/tmp/src/review_items.json'))
FD=json.load(open('/tmp/repo/food.json'))
# photo review rejects (contact-sheet numbers)
# Dec 21: user rule: a plant photo is fine when the food is that plant (kava, cassava, buckwheat, beans, matooke, pulaka, sugarcane, vanilla), so 31,53,68,216,269,342,422,451 are back in
rej=[4,15,18,43,69,71,83,90,96,124,143,144,190,243,244,255,276,293,326,335,344,353,373,396,405,437,440,453]
badimg={R[i][0] for i in rej}
# article fixes
for n in ['Gallo','Biere','Sibebe','Michelob Ultra','Rice and curry']: T.pop(n,None)
T['Adobo']='Adobo (Filipino dish)'; T['Tea']='Tea'
T['Poulet moambé']='Moambe chicken'; T['Poulet à la moambé']='Moambe chicken'
# junk in food.json
ren={'A palm wine':'Palm wine','Primarily Vietnamese iced coffee':'Vietnamese iced coffee'}
drop={'There','Kim Jong-un','Fijian'}
for k,v in FD.items():
    for f in ('food','drink'):
        if v.get(f):
            v[f]=[ren.get(n,n) for n in v[f] if n not in drop]
            if not v[f]: del v[f]
for o,n in ren.items():
    if o in T: T[n]=T.pop(o)
for n in drop: T.pop(n,None)
FOODW=re.compile(r'dish|food|drink|beverage|cuisine|soup|stew|bread|cake|pastry|dessert|sauce|cheese|meat|rice|noodle|dumpling|wine|beer|spirit|liquor|liqueur|brandy|rum\b|vodka|whisk|\btea\b|coffee|juice|porridge|salad|sausage|pie\b|snack|cocktail|curry|pudding|biscuit|milk|kebab|pancake|sandwich|alcohol|ferment|brew|lager|eaten|cooked|served|made from|made with|prepared',re.I)
ABBR=('lit','N.V','St','Dr','Mr','Mrs','e.g','i.e','c','ca','approx','U.S','U.K','No','vs','Ltd','Co','Inc','sp','spp','var')
def clean(s):
    s=re.sub(r'(?<![.!?:])\s*\n\s*',' ',s.strip()).split('\n')[0]
    s=re.sub(r'\s*\[[^\]]*\]','',s)  # IPA
    for _ in range(4):
        s=re.sub(r'\s*\((?:[^()]*(?:[:;]|pronounced|\blit\.|literally|[^\x00-\u024f\u2010-\u201f\u00b7])[^()]*|[\s,]*)\)','',s)
    s=re.sub(r'\s+([,.;])',r'\1',s); s=re.sub(r'\s{2,}',' ',s)
    return s.strip()
def sents(s):
    out=[]; d=0; st=0
    for i,ch in enumerate(s):
        if ch in '([': d+=1
        elif ch in ')]': d=max(0,d-1)
        elif ch in '.!?' and d==0 and (i+1==len(s) or (s[i+1]==' ' and i+2<len(s) and (s[i+2].isupper() or s[i+2] in '"“'))):
            w=re.search(r'([A-Za-z.]+)$',s[st:i]); w=w.group(1) if w else ''
            if w in ABBR or (len(w)==1 and w.isupper()): continue
            out.append(s[st:i+1].strip()); st=i+1
    if s[st:].strip(): out.append(s[st:].strip())
    return out
def first(ext):
    ss=sents(clean(ext))
    if not ss: return ''
    one=ss[0]
    def fixp(x):
        d=0; last=None
        for i,ch in enumerate(x):
            if ch=='(':
                if d==0: last=i
                d+=1
            elif ch==')': d=max(0,d-1)
        return (x[:last].rstrip(' ,;')+'.') if d>0 else x
    if len(ss)>1 and (len(one)<45 or (not FOODW.search(one) and FOODW.search(ss[1]))) and len(one)+len(ss[1])<320: one+=' '+ss[1]
    one=fixp(one)
    if one.endswith(':'): return ''
    return one
used=collections.defaultdict(set)
for k,v in FD.items():
    for f in ('food','drink'):
        for n in v.get(f) or []: used[n].add(k)
os.makedirs('/tmp/repo/food',exist_ok=True)
out={}; nphoto=0; places=set()
for n in sorted(used):
    a=T.get(n)
    if not a or a not in INFO: continue
    inf=INFO[a]; rec={'a':inf['title'],'d':first(inf['ext'])}
    if a=='Bryndzové halušky': rec['d']='Bryndzové halušky is one of the national dishes in Slovakia. This meal consists of halušky (boiled lumps of potato dough similar in appearance to gnocchi) and bryndza (a soft sheep cheese).'
    if a=='Humpback grouper': rec['d']='The humpback grouper (Chromileptes altivelis), also known as the panther grouper or barramundi cod, is a species of marine ray-finned fish.'
    if not rec['d']: print('no desc',n,a)
    img=inf.get('img')
    if img and img not in badimg and img in META:
        src='/tmp/src/fimg/'+hashlib.md5(img.encode()).hexdigest()[:12]+'.jpg'
        try: Image.open(src).verify(); okimg=True
        except Exception: okimg=False
        if okimg:
            h=hashlib.md5(img.encode()).hexdigest()[:12]; dst=f'/tmp/repo/food/{h}.jpg'
            if not os.path.exists(dst):
                im=Image.open(src); im=im.convert('RGB'); im.thumbnail((480,480)); im.save(dst,quality=80)
            m=META[img]; rec['i']=h; rec['c']=[m['artist'] or 'Unknown author', m['lic'] or '', m['file']]
            nphoto+=1; places|=used[n]
    if rec['d'] or rec.get('i'): out[n]=rec
json.dump(out,open('/tmp/repo/foodcards.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(FD,open('/tmp/repo/food.json','w'),ensure_ascii=False,indent=0)
print('names',len(used),'cards',len(out),'with photo',nphoto,'places with a photo',len(places),'of',len(FD))
