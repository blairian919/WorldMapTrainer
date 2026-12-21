import json, urllib.request, time, sys, os
A=json.load(open('/tmp/pron/aud_dl.json')); os.makedirs('/tmp/pron/audio',exist_ok=True)
UA={'User-Agent':'geo-learning-site-builder/1.0 (educational map site)'}
bad=[]
for h,v in A.items():
    p=f'/tmp/pron/audio/{h}.mp3'
    if os.path.exists(p) and os.path.getsize(p)>500: continue
    for t in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(v['mp3'],headers=UA),timeout=60) as r: b=r.read()
            open(p,'wb').write(b); break
        except Exception as e:
            print('retry',h,e,file=sys.stderr); time.sleep(3*(t+1))
    else: bad.append(h)
    time.sleep(0.2)
print('bad',bad)
