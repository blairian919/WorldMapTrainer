import json, re, urllib.request, urllib.parse, time, sys, html
exec(open('/tmp/pron/extract.py').read().split('res={}')[0])
E=json.load(open('/tmp/pron/ext2.json'))
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site)'}
def post(data):
    data={**data,'format':'json','formatversion':'2'}
    for t in range(8):
        try:
            req=urllib.request.Request('https://en.wikipedia.org/w/api.php',data=urllib.parse.urlencode(data).encode(),headers=UA)
            with urllib.request.urlopen(req,timeout=120) as r: return json.load(r)
        except Exception as e: print('retry',e,file=sys.stderr); time.sleep(4*(t+1))
    raise SystemExit('fail')
def isaudio(x): return bool(re.search(r'\.(ogg|oga|wav|mp3|flac|opus|webm)\s*$',x.strip(),re.I))
Q3="'"*3; Q2="'"*2
def plain(x):
    x=re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]",r"\1",x); x=x.replace(Q3,"").replace(Q2,"")
    x=re.sub(r'\{\{[^{}]*\}\}','',x); return re.sub(r'\s+',' ',x).strip(' ,;')
NAMED=re.compile(r'\s*[A-Za-z_0-9]+\s*=')
pieces=[]; meta={}
for t,r in E.items():
    m={}
    for j,(tp,sep) in enumerate(r.get('en',[])):
        ps=params(tp); aud=[p.split('=',1)[1].strip() for p in ps if re.match(r'\s*audio\s*=',p)]
        keep=[p for p in ps if not re.match(r'\s*audio\s*=',p)]
        if aud: m.setdefault('enaudio',[]).append(aud[0])
        pieces.append((t,f'en{j}','{{IPAc-en|'+'|'.join(keep)+'}}')); m.setdefault('ensep',[]).append(sep)
    for j,(tp,sep) in enumerate(r.get('rs',[])):
        ps=[p for p in params(tp) if not re.match(r'\s*link\s*=',p)]
        pieces.append((t,f'rs{j}','{{respell|'+'|'.join(ps)+'|link=no}}')); m.setdefault('rssep',[]).append(sep)
    if 'loc' in r:
        n=tname(r['loc']).lower(); ps=params(r['loc'])
        named={p.split('=',1)[0].strip():p.split('=',1)[1].strip() for p in ps if NAMED.match(p)}
        pos=[p for p in ps if not NAMED.match(p)]
        if n=='ipa': code=pos[0].strip() if pos else ''; ipa=pos[1] if len(pos)>1 else ''; rest=pos[2:]
        else: code=n[4:]; ipa=pos[0] if pos else ''; rest=pos[1:]
        aud=named.get('audio') or next((x for x in rest if isaudio(x)),None)
        if aud: m['locaudio']=aud.strip()
        m['code']=code
        if ipa.strip() and code: pieces.append((t,'loc','{{IPA|'+code+'|'+ipa+'|lang}}'))
        if r.get('nattpl'):
            nt=r['nattpl']; nm=tname(nt).lower(); lps=[p for p in params(nt) if not NAMED.match(p)]
            lc=nm[5:] if nm.startswith('lang-') else (lps[0].strip() if lps else '')
            txt=(lps[0] if lps else '') if nm.startswith('lang-') else (lps[1] if len(lps)>1 else '')
            if lc.split('-')[0].lower()==code.split('-')[0].lower() and plain(txt): m['nat']=plain(txt)
    meta[t]=m
out={}
B=120
for i in range(0,len(pieces),B):
    ch=pieces[i:i+B]
    txt='\n'.join(f'<div id="pz{i+j}">{p[2]}</div>' for j,p in enumerate(ch))
    d=post({'action':'parse','text':txt,'contentmodel':'wikitext','prop':'text','disablelimitreport':1,'disableeditsection':1,'title':'Sandbox'})
    h=d['parse']['text']
    for j,p in enumerate(ch):
        mm=re.search(rf'<div id="pz{i+j}">(.*?)</div>',h,re.S)
        frag=mm.group(1) if mm else ''
        frag=re.sub(r'<sup.*?</sup>','',frag,flags=re.S); frag=re.sub(r'<style.*?</style>','',frag,flags=re.S)
        frag=re.sub(r'<span class="error.*?</span>','[ERR]',frag,flags=re.S)
        out.setdefault(p[0],{})[p[1]]=html.unescape(re.sub(r'<[^>]+>','',frag)).strip()
    time.sleep(0.3)
for t,m in meta.items(): out.setdefault(t,{}).update(m)
json.dump(out,open('/tmp/pron/rendered2.json','w'),ensure_ascii=False,indent=0)
print(len(pieces),len(out))
for t in ['Turks and Caicos Islands','Costa Rica','Japan','Mexico','Texas','Hong Kong','Myanmar','Nepal']: print(t,out.get(t))
