import json, re
exec(open('/tmp/pron/extract.py').read().split('res={}')[0])
L=json.load(open('/tmp/pron/lead.json'))
def strip_refs(p):
    p=re.sub(r'<ref[^>/]*/>','',p)
    p=re.sub(r'<ref[^>]*>.*?</ref>','',p,flags=re.S)
    return re.sub(r'<!--.*?-->','',p,flags=re.S)
SEP=re.compile(r"^[\s,;:]*(?:<br\s*/?>|&nbsp;|\s)*(or|and|also|,|;)?[\s,;:]*(?:<br\s*/?>|&nbsp;|\s)*$",re.I)
def chain(p, tl, idx):
    """first template at idx plus adjacent ones of the same kind"""
    out=[(tl[idx][0],tl[idx][1],'')]
    end=tl[idx][0]+len(tl[idx][1])
    for pos,tp in tl[idx+1:]:
        if pos<end: continue
        gap=p[end:pos]
        m=SEP.match(gap)
        if not m or len(gap)>40: break
        out.append((pos,tp,(m.group(1) or ',').strip()))
        end=pos+len(tp)
    return out
res={}
for t,v in L.items():
    if not v or t.startswith('Template:'): continue
    p=strip_refs(first_para(v['text']))
    if "'''" not in p[:300]: continue
    T=templates(p)
    r={}
    en=[(pos,tp) for pos,tp in T if tname(tp).lower()=='ipac-en']
    rs=[(pos,tp) for pos,tp in T if tname(tp).lower()=='respell']
    if en: r['en']=[(tp,sep) for pos,tp,sep in chain(p,en,0)]; r['enpos']=en[0][0]
    if rs: r['rs']=[(tp,sep) for pos,tp,sep in chain(p,rs,0)]; r['rspos']=rs[0][0]
    loc=[(pos,tp) for pos,tp in T if tname(tp).lower()=='ipa' or re.fullmatch(r'ipa-[a-z]{2,3}(-[a-z]+)?',tname(tp).lower())]
    if loc:
        lp,lt=loc[0]; r['loc']=lt
        # native name: a lang/langx/lang-xx/transliteration template ending at most 80 chars before the IPA
        best=None
        for pos,tp in T:
            e=pos+len(tp)
            if e<=lp and lp-e<=80:
                nm=tname(tp).lower()
                if nm in ('langx','lang','transliteration','translit') or nm.startswith('lang-'):
                    if best is None or e>best[0]+len(best[1]): best=(pos,tp)
        if best: r['nattpl']=best[1]
    r['para']=p[:1500]
    res[t]=r
json.dump(res,open('/tmp/pron/ext2.json','w'),ensure_ascii=False,indent=0)
print(len(res),sum('en' in r for r in res.values()),sum(len(r.get('en',[]))>1 for r in res.values()))
