# Food cards for official US state foods and drinks, merged into foodcards.json (run after fc_build.py)
import json, re, hashlib, os
from PIL import Image
src=open('/tmp/repo/build-scripts/food/fc_build.py').read()
exec(src[src.index('FOODW='):src.index('used=collections')])
D=json.load(open('/tmp/src/states/stfood2.json')); T=D['titles']; R=D['res']; M=D['meta']
REV=json.load(open('/tmp/src/states/st_review.json'))
# photo review (contact-sheet numbers): logos, botanical drawings, beef-cut diagrams, trees or flowers without the food
rej=[12,20,21,24,39,49,60,61,63,71,72,75,81,85]
bad={REV[i][0] for i in rej}
FD=json.load(open('/tmp/repo/food.json')); FC=json.load(open('/tmp/repo/foodcards.json'))
names={n for k,v in FD.items() if k.startswith('s:') for f in ('food','drink') for n in v.get(f) or []}
# openings the sentence splitter cut badly (scientific names, pronunciation, a list)
FIXD={'Almond':'The almond is a species of tree from the genus Prunus. The fruit of the almond is a drupe, consisting of an outer hull and a hard shell with the seed, which is not a true nut.',
 'Jalapeño':'The jalapeño is a medium-sized chili pepper pod type cultivar of the species Capsicum annuum.',
 'Rye whiskey':'Rye whiskey can refer to two different, but related, types of whiskey: American rye whiskey, which is similar to bourbon whiskey, but must by law be distilled from at least 51 percent pure rye grain.'}
add=0; ph=0
for n in sorted(names):
    if n in FC or n not in T: continue
    r=R.get(T[n])
    if not r or r['disamb']: continue
    rec={'a':r['title'],'d':first(r['ext'])}
    img=(r.get('img') or '').replace(' ','_')
    if img and img not in bad and img in M:
        h=hashlib.md5(img.encode()).hexdigest()[:12]; s='/tmp/src/stfimg/'+h+'.jpg'; dst=f'/tmp/repo/food/{h}.jpg'
        if os.path.exists(s):
            if not os.path.exists(dst):
                im=Image.open(s).convert('RGB'); im.thumbnail((480,480)); im.save(dst,quality=80)
            m=M[img]; rec['i']=h; rec['c']=[m['artist'] or 'Unknown author', m['lic'] or '', m['file']]; ph+=1
    rec['d']=FIXD.get(r['title'],rec['d'])
    if rec['d'] or rec.get('i'): FC[n]=rec; add+=1
json.dump(FC,open('/tmp/repo/foodcards.json','w'),ensure_ascii=False,separators=(',',':'))
print('state cards added',add,'with photo',ph,'state names',len(names),'with a card',sum(n in FC for n in names))
