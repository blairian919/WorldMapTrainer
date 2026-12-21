# History, culture and food paragraphs for US states: verbatim, cited Wikipedia sentences (CC BY-SA 4.0)
import json, re, urllib.parse
S=json.load(open('/tmp/repo/states.json')); X=json.load(open('/tmp/src/states/stx.json')); P=json.load(open('/tmp/src/states/stpick.json'))
BR=json.load(open('/tmp/src/states/brit.json'))
src_code=open('/tmp/repo/build-scripts/history/compose.py').read()
for fn in ('ABBR=', 'def sents', 'def clean_wp', 'def lead', 'def wurl'):
    a=src_code.index(fn); b=src_code.index('\ndef ',a+5) if fn!='ABBR=' else src_code.index('\n',a)
    exec(src_code[a:b] if fn!='def wurl' else src_code[a:src_code.index('\n',a)])
LIC='CC BY-SA 4.0'
SKIP=re.compile(r'^(see also|references|notes|further reading|external links|bibliography|sources|citations|gallery|footnotes)',re.I)
FOOD=re.compile(r'cuisine|food|cooking|culinary|drink|wine|beer|brew|barbecue',re.I)
def tree(full,names=None):
    parts=re.split(r'\n(==+) ([^=\n]+?) ==+\n','\n'+full)
    if names is None:  # whole article: lead + level-2 sections
        subs=[]; i=1
        while i<len(parts)-2:
            if parts[i]=='==' and not SKIP.match(parts[i+1]):
                txt=parts[i+2]; j=i+3
                while not txt.strip() and j<len(parts)-2 and parts[j]!='==': txt=parts[j+2]; j+=3
                subs.append((parts[i+1].strip(),txt))
            i+=3
        return parts[0],subs
    i=1
    while i<len(parts)-2:
        if parts[i]=='==' and any(parts[i+1].strip().lower().startswith(n) for n in names):
            intro=parts[i+2]; subs=[]; j=i+3
            while j<len(parts)-2 and parts[j]!='==':
                if parts[j]=='===' and not SKIP.match(parts[j+1]):
                    txt=parts[j+2]; jj=j+3
                    while not txt.strip() and jj<len(parts)-2 and parts[jj] not in ('==','==='): txt=parts[jj+2]; jj+=3
                    subs.append((parts[j+1].strip(),txt))
                j+=3
            return intro,subs
        i+=3
    return '',[]
def ss(t): return [s for s in sents(clean_wp(re.sub(r'\[(?:[a-z]|\d{1,3}|note \d+)\]','',t))) if len(s.split())<=70 and '==' not in s and '[' not in s and s.rstrip()[-1:] in '.!?"”' and not re.search(r'\b(following|below|above|this list|broad outline|this article)\b',s,re.I)]
CTX=re.compile(r'(It|This|These|They|He|She|However|But|And|Also|In addition|Its|Their|Such)\b')
W_=lambda s:set(re.findall(r'[a-z]{4,}',s.lower()))
def near(a,b):
    x,y=W_(a),W_(b)
    return bool(x and y) and len(x&y)/min(len(x),len(y))>0.6
def take(lst,n,maxw=110,used=None):
    out=[];w=0
    for s in lst:
        if len(out)>=n: break
        if used is not None and (s in used or any(near(s,u) for u in used)): continue
        if not out and CTX.match(s): continue  # needs the sentence before it
        sw=len(s.split())
        if out and w+sw>maxw: break
        out.append(s); w+=sw
        if used is not None: used.add(s)
    return out
OUT={}; stats={}
for k,st in S.items():
    pk=P[k]; main=pk['main']; full=X[main]['full']; name=st['name']
    srcs=[]
    def src(key,label,url):
        for i,s in enumerate(srcs):
            if s['k']==key: return i+1
        srcs.append(dict(k=key,t=label,u=url,l=LIC)); return len(srcs)
    # history
    H=ss(lead(X[pk['hist']]['full'])); Hs=('wh',f'Wikipedia: “{pk["hist"]}”',wurl(pk['hist']))
    hi,hsub=tree(full,['history'])
    H2=ss(hi) or [x for _,t in hsub for x in ss(t)[:1]]; H2s=('wm',f'Wikipedia: “{main}”, History section',wurl(main,'History'))
    # culture
    if pk.get('cult'):
        ci,csub=tree(X[pk['cult']]['full']); Cs=('wc',f'Wikipedia: “{pk["cult"]}”',wurl(pk['cult']))
    else:
        ci,csub=tree(full,['culture','arts and culture','arts','society and culture']); Cs=('wc',f'Wikipedia: “{main}”, Culture section',wurl(main,'Culture'))
    if not ci.strip() and not csub:  # no culture section: use Sports or Religion where the article has them
        ci,csub=tree(full,['sports']); Cs=('wc',f'Wikipedia: “{main}”, Sports section',wurl(main,'Sports'))
    Cu=ss(ci)
    subs=[(n,ss(t)) for n,t in csub if not FOOD.search(n)]
    subs=[(n,x) for n,x in subs if x]
    if len(subs)<2:  # thin culture writing: add the first lines on religion and language from Demographics
        _,dsub=tree(full,['demographics'])
        subs+=[(n,ss(t)) for n,t in dsub if re.match(r'(religion|language)',n,re.I) and ss(t)]
    if not Cu and subs: Cu=subs[0][1]; subs=subs[1:]
    # food
    Fd=[]; Fs=None; ct=pk.get('cuis')
    if ct and (name.lower() in ct.lower() or ct=='Louisiana Creole cuisine') and not (k=='GA' or 'New York City' in ct):
        Fd=ss(lead(X[ct]['full'])); Fs=('wf',f'Wikipedia: “{ct}”',wurl(ct))
    if not Fd:
        for n,t in csub:
            if FOOD.search(n) and ss(t):
                Fd=ss(t); Fs=(Cs[0]+'f',Cs[1].replace(', Culture section','')+f', {n} section',wurl(pk.get('cult') or main,n.replace(' ','_'))); break
    if not Fd:
        _,msub=tree(full,['culture','economy','agriculture'])
        for n,t in msub:
            if re.search(r'cuisine|food',n,re.I) and ss(t): Fd=ss(t); Fs=('wf',f'Wikipedia: “{main}”, {n} section',wurl(main,n.replace(' ','_'))); break
    if not Fd and ct and k not in ('GA','NY'):
        Fd=ss(lead(X[ct]['full'])); Fs=('wf',f'Wikipedia: “{ct}”',wurl(ct))
    pop=st['population']
    tier=4 if pop>=10_000_000 and (pk.get('cult') or len(subs)>=3) else 3 if (pop>=4_000_000 or pk.get('cult')) else 2
    used=set(); paras=[]; fp=[]
    def para(*chunks, into=None):
        p=[]
        for lst,sinfo in chunks:
            if lst and sinfo: n=src(*sinfo); p+=[[s,n] for s in lst]
        if p: (paras if into is None else into).append(p)
    subfirst=lambda m,maxw: take([x[0] for _,x in subs][:m],m,maxw,used)
    if len([x for x in H if not CTX.match(x)])<2: H=H+[]; Hs1=True
    def hpara(n,maxw):
        a=take(H,n,maxw,used)
        b=take(H2,n-len(a),maxw-sum(len(x.split()) for x in a),used) if len(a)<2 else []
        para((a,Hs),(b,H2s))
    if tier==4:
        hpara(4,110)
        rest=take(H,4,100,used); para((rest,Hs)) if len(rest)>=2 else para((take(H2,3,100,used),H2s))
        para((take(Cu,4,110,used),Cs))
        para((subfirst(5,120),Cs))
    elif tier==3:
        hpara(3,90)
        rest=take(H,3,80,used); para((rest,Hs)) if len(rest)>=2 else para((take(H2,2,80,used),H2s))
        para((take(Cu,3,90,used),Cs),(subfirst(3,70),Cs))
    else:
        hpara(3,80)
        para((take(Cu,2,60,used),Cs),(subfirst(2,50),Cs))
    if Fd:
        para((take(Fd,4,110,used),Fs),into=fp)
        if tier>=3: 
            r=take(Fd,3 if tier==4 else 2,90,used)
            if len(r)>=2: para((r,Fs),into=fp)
    stats[tier]=stats.get(tier,0)+1
    more=[['Britannica','https://www.britannica.com/'+BR[k]]] if k in BR else []
    OUT['s:'+k]={'p':paras,'f':fp,'s':[{kk:vv for kk,vv in s.items() if kk!='k'} for s in srcs],'m':more,'tier':tier}
json.dump(OUT,open('/tmp/src/states/sthist.json','w'),ensure_ascii=False,separators=(',',':'))
print(stats,'with food text',sum(1 for v in OUT.values() if v['f']),'paras',sum(len(v['p']) for v in OUT.values()))
