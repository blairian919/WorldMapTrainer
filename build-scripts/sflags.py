import json, sys, time, urllib.request, urllib.parse, hashlib
UA = {'User-Agent': 'geo-learning-site-builder/1.0 (educational map site build)'}
names = json.loads(sys.argv[1])
for ab, nm in names.items():
    out = f'/tmp/sflags/{ab}.svg'
    try:
        if open(out).read(200): continue
    except FileNotFoundError: pass
    fn = f'Flag_of_{nm.replace(" ", "_")}.svg'
    h = hashlib.md5(fn.encode()).hexdigest()
    url = f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(fn)}'
    for a in range(8):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            open(out, 'wb').write(data); print(ab, len(data), flush=True); break
        except Exception as e:
            print(ab, 'retry', str(e)[:50], flush=True); time.sleep(15)
    time.sleep(8)
