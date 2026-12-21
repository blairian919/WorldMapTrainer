# Download accepted culture photos from upload.wikimedia.org, resize to 900px JPEG
import json, hashlib, io, time, urllib.request, urllib.parse, os, sys
from PIL import Image
m = json.load(open('/home/user/build/culture/imgmeta.json')); ok = json.load(open('/home/user/build/culture/imgok.json'))
UA = {'User-Agent': 'WorldMapTrainer-builder/1.0 (educational geography site)'}
for k in ok:
    dst = '/home/user/build/culture/img/' + k.replace(':', '-') + '.jpg'
    if os.path.exists(dst): continue
    f = m[k]['file'].replace(' ', '_'); h = hashlib.md5(f.encode()).hexdigest()
    url = f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/' + urllib.parse.quote(f) + '/960px-' + urllib.parse.quote(f) + ('.jpg' if f.lower().endswith(('.tif', '.tiff')) else '')
    for a in range(12):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read(); break
        except urllib.error.HTTPError as e:
            print(k, 'http', e.code, flush=True); time.sleep(30); b = None
    if not b: continue
    im = Image.open(io.BytesIO(b)); im.draft('RGB', (1800, 1800)); im = im.convert('RGB'); im.thumbnail((640, 640))
    im.save(dst, quality=72, optimize=True)
    print(k, len(b) // 1024, 'KB ->', os.path.getsize(dst) // 1024, 'KB', flush=True)
    time.sleep(12)
