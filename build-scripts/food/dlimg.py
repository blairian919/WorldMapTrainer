import json, urllib.request, urllib.parse, os, time, sys, hashlib
M=json.load(open('/tmp/src/foodfinal.json'))['meta']
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site build)'}
def urls(f):
    f=f.replace(' ','_'); h=hashlib.md5(f.encode()).hexdigest(); q=urllib.parse.quote(f)
    base=f'https://upload.wikimedia.org/wikipedia/commons'
    ext='.png' if f.lower().endswith(('.svg','.tif','.tiff')) else ''
    return [f'{base}/thumb/{h[0]}/{h[:2]}/{q}/640px-{q}{ext}', f'{base}/{h[0]}/{h[:2]}/{q}']
ok=0
for k,m in M.items():
    p='/tmp/src/fimg/'+hashlib.md5(k.encode()).hexdigest()[:12]+'.jpg'
    if os.path.exists(p) and os.path.getsize(p)>1000: ok+=1; continue
    done=False
    for u in urls(m['file']):
        for a in range(3):
            try:
                b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read(); open(p,'wb').write(b); done=True; break
            except urllib.error.HTTPError as e:
                if e.code in (400,404): break
                print('retry',k,e,file=sys.stderr,flush=True); time.sleep(5*(a+1))
            except Exception as e: print('retry',k,e,file=sys.stderr,flush=True); time.sleep(5*(a+1))
        if done: break
    if done: ok+=1
    else: print('FAIL',k,file=sys.stderr,flush=True)
    time.sleep(0.2)
print('ok',ok,'of',len(M))
