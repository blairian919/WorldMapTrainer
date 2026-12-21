import json, re
L=json.load(open('/tmp/pron/lead.json'))
def templates(s, start=0, end=None):
    """yield (pos, text) of top-level and nested templates in s[start:end]"""
    end=len(s) if end is None else end
    out=[]; stack=[]; i=start
    while i<end-1:
        if s.startswith('{{',i): stack.append(i); i+=2; continue
        if s.startswith('}}',i) and stack:
            b=stack.pop(); out.append((b,s[b:i+2])); i+=2; continue
        i+=1
    return sorted(out)
def top_templates(s):
    out=[]; d=0; b=0; i=0
    while i<len(s)-1:
        if s.startswith('{{',i):
            if d==0: b=i
            d+=1; i+=2; continue
        if s.startswith('}}',i) and d:
            d-=1; i+=2
            if d==0: out.append((b,s[b:i]))
            continue
        i+=1
    return out
def first_para(s):
    i=0; n=len(s); depth=0; ref=False
    # skip to first ''' at depth 0
    while i<n:
        if s.startswith('<!--',i):
            j=s.find('-->',i); i=n if j<0 else j+3; continue
        if s.startswith('{{',i) or s.startswith('{|',i): depth+=1; i+=2; continue
        if (s.startswith('}}',i) or s.startswith('|}',i)) and depth: depth-=1; i+=2; continue
        if s.startswith('[[File:',i) or s.startswith('[[Image:',i):
            d=0; j=i
            while j<n:
                if s.startswith('[[',j): d+=1; j+=2; continue
                if s.startswith(']]',j):
                    d-=1; j+=2
                    if d==0: break
                    continue
                j+=1
            i=j; continue
        if depth==0 and s.startswith("'''",i): break
        i+=1
    if i>=n:
        # bold name sits inside a one-line template such as {{nihongo|'''Sushi'''|...}} or {{lang|fr|'''X'''}}
        for pos,tp in top_templates(s):
            nm=tname(tp).lower()
            if "'''" in tp and '\n' not in tp and not nm.startswith(('infobox','short description')):
                i=pos; break
    st=i; depth=0
    while i<n:
        if s.startswith('<!--',i):
            j=s.find('-->',i); i=n if j<0 else j+3; continue
        if re.match(r'<ref[^>]*/>',s[i:i+300]): i=s.find('>',i)+1; continue
        if s.startswith('<ref',i): ref=True
        if s.startswith('</ref>',i): ref=False
        if s.startswith('{{',i): depth+=1; i+=2; continue
        if s.startswith('}}',i) and depth: depth-=1; i+=2; continue
        if depth==0 and not ref and s.startswith('\n\n',i): break
        i+=1
    return s[st:i]
def tname(t): return re.match(r'\{\{\s*([^|}]+)',t).group(1).strip()
def params(t):
    body=t[2:-2]; parts=[]; d=0; cur=''; i=0; sq=0
    while i<len(body):
        if body.startswith('{{',i): d+=1; cur+='{{'; i+=2; continue
        if body.startswith('}}',i): d-=1; cur+='}}'; i+=2; continue
        if body.startswith('[[',i): sq+=1; cur+='[['; i+=2; continue
        if body.startswith(']]',i): sq-=1; cur+=']]'; i+=2; continue
        if body[i]=='|' and d==0 and sq==0: parts.append(cur); cur=''; i+=1; continue
        cur+=body[i]; i+=1
    parts.append(cur); return parts[1:]
res={}
for t,v in L.items():
    if not v or t.startswith('Template:'): continue
    p=first_para(v['text'])
    if "'''" not in p[:300]: res[t]={'bad':p[:80]}; continue
    r={}
    for pos,tp in templates(p):
        n=tname(tp); nl=n.lower()
        if nl=='ipac-en' and 'en' not in r: r['en']=tp; r['enpos']=pos
        elif nl=='respell' and 'rs' not in r: r['rs']=tp; r['rspos']=pos
        elif (nl=='ipa' or re.fullmatch(r'ipa-[a-z]{2,3}(-[a-z]+)?',nl)) and 'loc' not in r: r['loc']=tp; r['locpos']=pos
        elif nl in ('langx','lang') or nl.startswith('lang-'):
            r.setdefault('lang',[]).append((pos,tp))
            if 'loc' in r and 'locpos' in r and pos<r['locpos']: pass
        elif nl=='audio' and 'audio' not in r: r['audio']=tp
    r['para']=p[:1500]
    res[t]=r
json.dump(res,open('/tmp/pron/ext.json','w'),ensure_ascii=False,indent=0)
bad=[t for t,r in res.items() if 'bad' in r]
print('articles',len(res),'bad',len(bad),bad[:20])
print('en',sum('en' in r for r in res.values()),'rs',sum('rs' in r for r in res.values()),'loc',sum('loc' in r for r in res.values()),'audio-any',sum(('audio=' in (r.get('en','')+r.get('loc','')) or 'audio' in r) for r in res.values()))
rs_before=[t for t,r in res.items() if 'rs' in r and ('en' not in r or r['rspos']<r['enpos'])]
print('respell without/before IPA',rs_before[:20])
