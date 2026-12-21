import json, re, html, os, urllib.parse
import xml.etree.ElementTree as ET
C=json.load(open('/tmp/repo/countries.json')); W=json.load(open('/tmp/src/wp.json')); X=json.load(open('/tmp/src/wpx.json'))
REG=json.load(open('/tmp/src/fbreg.json'))
exec(open('/tmp/src/maps.py').read())  # oh, ca, loc, indep maps (from build.py logic)
ABBR=r'(?:\b[A-Z]|\bc|\bca|\bSt|\bMt|\bDr|\bMr|\bMrs|\bNo|\bi\.e|\be\.g|\bapprox|\bJr|\bSr|\bvs|\bFt|\bGen|\bLt|\bCol|\bRev|\bEst|\bInc|\bCo|\bAve|\bU\.S|\bU\.K|\bB\.C|\bA\.D)$'
def sents(t):
    t=re.sub(r'\s+',' ',t).strip()
    parts=re.split(r'(?<=[.!?])(?<!\.\.\.)\s+(?=[A-Z0-9"“(\'])',t)
    out=[]
    for p in parts:
        if out and re.search(ABBR,out[-1][:-1]): out[-1]+=' '+p
        else: out.append(p)
    return [s for s in out if len(s)>25 and s[-1] in '.!?"”']
def clean_wp(t):
    t=re.sub(r'\s*\((?:[^()]*\([^()]*\))*[^()]*(?:pronounced|listen|IPA|/[^/]+/|[ˈˌəɪʊæɔʃʒθðŋ])[^()]*\)','',t)
    t=re.sub(r'\s*\(\s*[;,]?\s*\)','',t)
    t=re.sub(r' ,',',',t)
    return t
def section(full, names):
    if not full: return ''
    parts=re.split(r'\n(==+) ([^=\n]+?) ==+\n',full)
    # parts: lead, lvl, name, text, lvl, name, text...
    for i in range(1,len(parts)-2,3):
        if parts[i]=='==' and any(parts[i+1].strip().lower().startswith(n) for n in names):
            txt=parts[i+3-1+1-1] if False else parts[i+2]
            j=i+3; acc=txt
            while not acc.strip() and j<len(parts)-2 and parts[j]!='==': acc=parts[j+2]; j+=3
            return acc
    return ''
def lead(full): return re.split(r'\n==',full or '',1)[0]
def fbclean(t):
    t=html.unescape(re.sub(r'<[^>]+>',' ',t or ''))
    t=re.sub(r'\b([A-Z][A-Z\'\-]{1,})\b',lambda m:m.group(1).title() if m.group(1).rstrip("'") not in ('UK','US','USSR','UN','EU','NATO','II','III','IV','VI','VII','VIII','IX','XI','XII','XIV','XV','XVI','XVIII','UNESCO','EFTA','ASEAN','OECD','WTO','OPEC','GDP','AIDS','HIV','ETA','PLO','IRA','DPRK','ROK','PRC','ROC','SAR','PNG','UAE','DRC','CAR','AU','ECOWAS','SADC','CIS','GCC','UNITA','MPLA','ANC','FRELIMO','FARC','TPLF','ISIS','ISIL','KMT','LDP','PRI','SWAPO','ZANU','ZANU-PF') else m.group(1),t)
    return re.sub(r'\s+',' ',t).strip()
def fblist(t,n=5):
    t=fbclean(t); t=re.split(r'\bnote\b\s*\d*:?',t)[0].strip().rstrip(';,. ')
    t=re.sub(r'\s*\((?:\d{4}|\d{4}-\d{2,4})\s*est\.?\)','',t)
    for _ in range(2): t=re.sub(r'\s*\([^()]{26,}\)','',t)
    t=t.rstrip(';,. ')
    items=[x.strip() for x in re.split(r',\s*(?![^()]*\))',t) if x.strip()]
    more=len(items)>n
    s=', '.join(items[:n])
    return s+(', and others' if more else ''), bool(items)
def ohsum(slug):
    p=f'/tmp/src/oh/{slug}.xml'
    if not os.path.exists(p): return ''
    ns={'t':'http://www.tei-c.org/ns/1.0'}
    r=ET.parse(p).getroot()
    for d in r.iter('{http://www.tei-c.org/ns/1.0}div'):
        if d.get('{http://www.w3.org/XML/1998/namespace}id')=='summary':
            for pp in d.findall('t:p',ns):
                for f in pp.findall('t:figure',ns): pp.remove(f)
                t=re.sub(r'\s+',' ',''.join(pp.itertext())).strip()
                if len(t)>40: return t
    return ''
def wurl(t,sec=None): return 'https://en.wikipedia.org/wiki/'+urllib.parse.quote(t.replace(' ','_'),safe='(),\'')+('#'+sec if sec else '')
LIC_WP='CC BY-SA 4.0'; LIC_PD='Public domain (US government work)'
STOP=('Islands','Island','Republic','Saint','United','States','Kingdom','South','North','Democratic','People','Federated','Territory')
def okt(t,title):
    if not t or t==title: return t
    words=[w for w in re.findall(r'[A-Za-zÀ-ÿ]+',title.split(' (')[0]) if len(w)>3 and w not in STOP]
    if t.startswith('Saint Martin (island)'): return None
    return t if any(w.lower() in t.lower() for w in words) or t in ('Chinese culture',) else None
OUT={}; stats={0:0,1:0,2:0,3:0,4:0}
for k,c in C.items():
    v=dict(W.get(k,{})); title=v.get('title',c['name']); full=(X.get(title) or {}).get('full','')
    v['hist']=okt(v.get('hist'),title); v['cult']=okt(v.get('cult'),title)
    srcs=[]; 
    def src(key,label,url,lic,note=None):
        for i,s in enumerate(srcs):
            if s['k']==key: return i+1
        srcs.append(dict(k=key,t=label,u=url,l=lic,**({'n':note} if note else {}))); return len(srcs)
    # history text
    H=[];Hs=None
    if v.get('hist') and v['hist']!=title and X.get(v['hist'],{}).get('lead'):
        H=sents(clean_wp(X[v['hist']]['lead'])); Hs=('wh',f'Wikipedia: “{v["hist"]}”',wurl(v['hist']),LIC_WP)
    else:
        t=section(full,['history'])
        if t: H=sents(clean_wp(t)); Hs=('wh',f'Wikipedia: “{title}”, History section',wurl(title,'History'),LIC_WP)
    Cu=[];Cs=None
    if v.get('cult') and v['cult']!=title and X.get(v['cult'],{}).get('lead'):
        Cu=sents(clean_wp(X[v['cult']]['lead'])); Cs=('wc',f'Wikipedia: “{v["cult"]}”',wurl(v['cult']),LIC_WP)
    else:
        t=section(full,['culture','arts and culture','society and culture','culture and'])
        if t: Cu=sents(clean_wp(t)); Cs=('wc',f'Wikipedia: “{title}”, Culture section',wurl(title,'Culture'),LIC_WP)
    L=sents(clean_wp(lead(full)))
    Ls=('wl',f'Wikipedia: “{title}”',wurl(title),LIC_WP)
    fb=json.load(open(f'/tmp/src/fb/{k}.json')) if k in REG else None
    FBs=('fb',f'CIA World Factbook: {c["name"]} (final edition, 2026)','https://github.com/factbook/factbook.json/blob/master/'+REG[k],LIC_PD,'The CIA stopped publishing the Factbook in February 2026; this links an open-data copy of its last edition.') if fb else None
    B=sents(fbclean(fb['Introduction']['Background']['text'])) if fb and fb.get('Introduction',{}).get('Background') else []
    ppl=[]
    if fb:
        P=fb.get('People and Society',{}); G=fb.get('Government',{})
        e,ok=fblist(P.get('Ethnic groups',{}).get('text',''))
        if ok and len(e)<260: ppl.append(f'The main ethnic groups are {e}.')
        lt=P.get('Languages',{}); lt=lt.get('Languages',lt).get('text','') if isinstance(lt,dict) else ''
        l,ok=fblist(lt)
        if ok and len(l)<260: ppl.append(f'Languages spoken include {l}.')
        r,ok=fblist(P.get('Religions',{}).get('text',''))
        if ok and len(r)<260: ppl.append(f'By religion, the population is {r}.')
        Hh=G.get('National heritage',{})
        tot=fbclean(Hh.get('total World Heritage Sites',{}).get('text','')); sel=fbclean(Hh.get('selected World Heritage Site locales',{}).get('text',''))
        if tot:
            tot=re.sub(r';?\s*note\b.*','',tot).strip(); m=re.match(r'(\d+)\s*\((.*)\)',tot)
            if m:
                n=int(m.group(1)); sites=[re.sub(r'\s*\([cnm]\)\s*$','',s).strip() for s in re.split(r';\s*',sel) if s.strip()][:3]
                ppl.append(f'It has {n} UNESCO World Heritage Site{"s" if n!=1 else ""} ({m.group(2)})'+(f', including {", ".join(sites[:-1])+" and "+sites[-1] if len(sites)>1 else sites[0]}' if sites else '')+'.')
    OH=None
    if k in oh:
        s=sents(ohsum(oh[k].rsplit('/',1)[1]))
        if s: OH=(s[:2],('oh',f'U.S. Department of State, Office of the Historian: {c["name"]}',oh[k],LIC_PD))
    pop=c.get('population') or 0
    hasHA=bool(v.get('hist') and v['hist']!=title); hasCA=bool(v.get('cult') and v['cult']!=title)
    if pop>=10_000_000 and hasHA and hasCA and len(H)>=4 and len(Cu)>=3: tier=4
    elif pop>=1_000_000 and (H or B) and (Cu or ppl): tier=3
    elif (H or B or L) and (Cu or ppl): tier=2
    elif H or B or L or Cu: tier=1
    else: tier=0
    def take(lst,n,maxw=110,start=0):
        out=[];w=0
        for s in lst[start:start+n]:
            sw=len(s.split())
            if out and w+sw>maxw: break
            out.append(s); w+=sw
        return out
    paras=[]
    def para(*chunks):
        p=[]
        for ss,sinfo in chunks:
            if ss and sinfo: n=src(*sinfo); p+=[[s,n] for s in ss]
        if p: paras.append(p)
    if tier==4:
        para((take(H,4),Hs))
        para((take(B,3,90),FBs),(OH[0][:1] if OH else [],OH[1] if OH else None)) if B else para((take(H,4,110,4),Hs),(OH[0][:1] if OH else [],OH[1] if OH else None))
        para((take(Cu,4),Cs))
        para((ppl,FBs)) if ppl else para((take(Cu,3,100,4),Cs))
    elif tier==3:
        para((take(H,3,80),Hs),(take(B,2,60),FBs)) if H else para((take(B,3),FBs))
        if Cu: para((take(Cu,3),Cs))
        tail=[]
        para((ppl,FBs),(OH[0][:1] if OH else [],OH[1] if OH else None))
    elif tier==2:
        if H: para((take(H,2,70),Hs),(take(B,1,40),FBs))
        elif B: para((take(B,3),FBs))
        else: para((take(L,3),Ls))
        para((take(Cu,2,70),Cs),(ppl[:3],FBs))
    elif tier==1:
        if L: para((take(L,2,60),Ls),(take(H,2,60),Hs) if H else ([],None),(take(B,1,40),FBs) if B and not H else ([],None),(take(Cu,1,40),Cs) if Cu else ([],None))
        elif H: para((take(H,3),Hs))
        elif B: para((take(B,3),FBs))
        else: para((take(Cu,3),Cs))
    stats[tier]+=1
    more=[]
    if v.get('brit'): more.append(['Britannica','https://www.britannica.com/'+v['brit']])
    if k in indep: more.append(['UNESCO World Heritage','https://whc.unesco.org/en/statesparties/'+k.lower()])
    if k in ca: more.append(['Cultural Atlas',ca[k]])
    if k in loc: more.append(['Library of Congress Country Study'+(' (Caribbean Islands, 1987)' if 'Caribbean' in loc[k] else ''),'https://www.loc.gov/collections/country-studies/?q='+urllib.parse.quote(loc[k].split(' (')[0])])
    if k in oh and not any(s['k']=='oh' for s in srcs): more.append(['U.S. State Department history',oh[k]])
    OUT[k]={'p':paras,'s':[{kk:vv for kk,vv in s.items() if kk!='k'} for s in srcs],'m':more,'tier':tier}
json.dump(OUT,open('/tmp/src/history.json','w'),ensure_ascii=False,separators=(',',':'))
print(stats)
