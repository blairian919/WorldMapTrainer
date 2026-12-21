import json, urllib.request, urllib.parse, time, sys, re, html
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site)'}
def api(params):
    params={**params,'format':'json','formatversion':'2'}
    u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(params)
    for t in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60) as r: return json.load(r)
        except Exception as e: print('retry',e,file=sys.stderr); time.sleep(4*(t+1))
    raise SystemExit('fail')
A=json.load(open('/tmp/pron/audiolist.json')); M={}
for i in range(0,len(A),40):
    ch=A[i:i+40]
    d=api({'action':'query','titles':'|'.join('File:'+a for a in ch),'prop':'videoinfo','viprop':'url|derivatives|extmetadata|size|mime'})
    q=d['query']; norm={x['to']:x['from'] for x in q.get('normalized',[])}
    for p in q['pages']:
        src=norm.get(p['title'],p['title'])[5:]
        vi=(p.get('videoinfo') or [None])[0]
        if not vi: M[src]=None; continue
        em=vi.get('extmetadata',{})
        art=html.unescape(re.sub(r'<[^>]+>','',em.get('Artist',{}).get('value',''))).strip()
        M[src]={'file':p['title'][5:],'url':vi.get('url','').split('?')[0],'lic':em.get('LicenseShortName',{}).get('value'),'art':art,'dur':vi.get('duration'),'mime':vi.get('mime'),
                'mp3':next((x['src'] for x in vi.get('derivatives',[]) if 'mp3' in (x.get('type') or '') or x['src'].endswith('.mp3')),None),
                'desc':html.unescape(re.sub(r'<[^>]+>','',em.get('ImageDescription',{}).get('value','')))[:200]}
    time.sleep(0.3)
json.dump(M,open('/tmp/pron/audmeta.json','w'),ensure_ascii=False,indent=0)
import collections
print(len(M),'missing',sum(1 for v in M.values() if not v),'nomp3',sum(1 for v in M.values() if v and not v['mp3']))
print(collections.Counter(v['lic'] for v in M.values() if v).most_common())
