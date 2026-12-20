# Download capital photos (500px thumbs from upload.wikimedia.org), shrink, write site/capitals/XX.jpg
import json, re, time, io, os, sys, urllib.request, urllib.parse
from PIL import Image
caps = json.load(open('/home/user/build/capimg.json'))
os.makedirs('/home/user/site/capitals', exist_ok=True)
UA = {'User-Agent': 'geo-learning-site-builder/1.0 (educational map site build)'}
done = 0
for cc, e in sorted(caps.items()):
    dst = f'/home/user/site/capitals/{cc}.jpg'
    if os.path.exists(dst): continue
    m = re.search(r'/wikipedia/(commons)/thumb/(.+?)/(\d+)px-([^?]+)', e['thumb'])
    if not m: print('skip non-commons', cc, e['thumb'][:80]); continue
    url = f'https://upload.wikimedia.org/wikipedia/commons/thumb/{m.group(2)}/500px-{m.group(4)}'
    for attempt in range(5):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read(); break
        except urllib.error.HTTPError as err:
            if err.code == 429: time.sleep(10); continue
            # some files are smaller than 500px; fall back to the original thumb
            url = 'https://upload.wikimedia.org/wikipedia/commons/thumb/' + m.group(2) + '/' + m.group(3) + 'px-' + m.group(4)
            time.sleep(1)
    else: print('fail', cc); continue
    im = Image.open(io.BytesIO(data)).convert('RGB')
    if im.width > 480: im = im.resize((480, round(im.height * 480 / im.width)), Image.LANCZOS)
    im.save(dst, 'JPEG', quality=70, optimize=True, progressive=True)
    e['file'] = urllib.parse.unquote(m.group(2).split('/')[-1])
    done += 1; time.sleep(0.4)
json.dump(caps, open('/home/user/build/capimg.json', 'w'), indent=1)
print('downloaded', done)
