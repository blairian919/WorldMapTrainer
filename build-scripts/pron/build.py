import json, re, hashlib, unicodedata
O=json.load(open('/tmp/pron/rendered2.json')); AM=json.load(open('/tmp/pron/audmeta.json'))
w=json.load(open('/tmp/repo/wiki.json')); cm=json.load(open('/tmp/pron/capmap.json')); FC=json.load(open('/tmp/repo/foodcards.json'))
# which word of the name the English pronunciation covers, where it covers only part of it
WORD={'Åland':'Åland','Bouvet Island':'Bouvet','Cocos (Keeling) Islands':'Cocos','Cape Verde':'Verde','Cayman Islands':'Cayman',
'Dominican Republic':'Dominican','Falkland Islands':'Falkland','Faroe Islands':'Faroe','Norfolk Island':'Norfolk','French Polynesia':'Polynesia',
'Saint Vincent and the Grenadines':'Grenadines','Isle of Man':'Man','Saint Lucia':'Lucia','North Macedonia':'Macedonia','New Caledonia':'Caledonia',
'Pitcairn Islands':'Pitcairn','Saint Pierre and Miquelon':'Miquelon','Turks and Caicos Islands':'Turks and Caicos','New Hampshire':'Hampshire',
'North Carolina':'Carolina','South Carolina':'Carolina','North Dakota':'Dakota','South Dakota':'Dakota','Rhode Island':'Rhode','Canary Islands':'Canary',
'Navassa Island':'Navassa','Howland Island':'Howland','Jarvis Island':'Jarvis','Kingman Reef':'Kingman','Palmyra Atoll':'Palmyra',
'St Helier':'Helier','Kuwait City':'Kuwait','Cockburn Town':'Cockburn','Port Vila':'Vila','Las Palmas':'Las Palmas','Laayoune':'Laayoune',
'Jollof rice':'Jollof','Nanaimo bar':'Nanaimo','Soup joumou':'joumou','Beef Stroganoff':'Stroganoff','Rum and Coke':'Cuba Libre',
'Greek salad':'Horiatiki','Kumis':None}
# food cards: only when the article is about that exact name, plus these checked by hand
FOOD_OK={'Rum and Coke','Greek salad','Crayfish party','Parmesan','Koshary','Phat kaphrao','Larb','Kabuli pulao','Dhindo','Brik','Mussel','Adobo (Filipino dish)','Chacha (brandy)','Chinotto (drink)','Curaçao (liqueur)','Mate (drink)','Griot (food)','Puri (food)'}
DROP_LOC={'Goulash','Khachapuri','Baklava','Roti canai'}
DROP_ALL={'Roti canai'}
NAT_FIX={'Mexico':'México','Heineken':None}
def norm(s): return re.sub(r'[^a-z]','',unicodedata.normalize('NFKD',s.split(' (')[0]).encode('ascii','ignore').decode().lower())
def joined(v,p):
    parts=[]
    for j in range(6):
        if f'{p}{j}' not in v: break
        sep=(v.get(p+'sep') or [''])[j] if j else ''
        x=v[f'{p}{j}'].strip()
        if not x: continue
        parts.append(((' '+sep+' ') if sep and sep not in ',;' else ((sep or ',')+' ')) if parts else ''); parts.append(x)
    return ''.join(parts).strip()
def ahash(f): return hashlib.md5(f.encode()).hexdigest()[:12]
AUD={}
def aud(f):
    m=AM.get(f)
    if not m or not m.get('mp3'): return None
    h=ahash(m['file']); AUD[h]={'mp3':m['mp3'],'c':[m['art'] or 'unknown',m['lic'] or '',m['file']]}; return h
def entry(t):
    if t in DROP_ALL: return None
    v=O.get(t) or {}
    e={}
    s=joined(v,'rs'); i=joined(v,'en')
    loc=v.get('loc','')
    if loc.startswith('English: /') and not i: i=loc[9:].strip(); loc=''
    if t in DROP_LOC: loc=''
    if s: e['s']=s
    if i: e['i']=i
    if t in WORD and WORD[t]: e['w']=WORD[t]
    if t in WORD and WORD[t] is None: e.pop('s',None); e.pop('i',None)
    if (s or i) and v.get('enaudio') and ('s' in e or 'i' in e):
        hs=[h for h in (aud(a) for a in v['enaudio']) if h]
        if hs: e['a']=hs
    m=re.match(r'^(.*?):\s*(\[.*\]|/.*/)$',loc)
    if m and '[ERR]' not in loc:
        e['l']=m.group(1).strip(); e['li']=m.group(2)
        nat=NAT_FIX.get(t,v.get('nat'))
        if nat:
            nat=re.sub(r'^:?[a-z]{2,3}(-[a-z]+)?:','',nat).strip()
            if re.search(r'\w',nat) and '[ERR]' not in nat and 'undefined' not in nat and norm(nat)!=norm(t): e['n']=nat
        if v.get('locaudio'):
            h=aud(v['locaudio'])
            if h: e['la']=h
    if not e: return None
    e['t']=v.get('title') or t
    return e
P={}; caps={}; places={}; foods={}
for k,x in w.items():
    if k.startswith('w:') or not x or not x.get('title'): continue
    e=entry(x['title'])
    if e: P[x['title']]=e; places[k]=x['title']
for k,t in cm.items():
    if not t: continue
    e=entry(t)
    if e: P[t]=e; caps[k]=t
for n,c in FC.items():
    t=c.get('a')
    if not t: continue
    if norm(t)!=norm(n) and t not in FOOD_OK: continue
    e=entry(t)
    if e: P[t]=e; foods[n]=t
json.dump({'p':P,'k':places,'c':caps,'f':foods,'a':{h:v['c'] for h,v in AUD.items()}},open('/tmp/pron/pron.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(AUD,open('/tmp/pron/aud_dl.json','w'),ensure_ascii=False,indent=0)
print('entries',len(P),'places',len(places),'caps',len(caps),'foods',len(foods),'audio',len(AUD))
print('places with respell',sum(1 for t in places.values() if 's' in P[t]),'with any English',sum(1 for t in places.values() if 's' in P[t] or 'i' in P[t]),'with audio',sum(1 for t in places.values() if 'a' in P[t] or 'la' in P[t]))
for t in ['Qatar','Cape Verde','Mexico','Pizza','Rum and Coke','Paris','Belgrade','Nouméa','Kumis']: print(t,P.get(t))
