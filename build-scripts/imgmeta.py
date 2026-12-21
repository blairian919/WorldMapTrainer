# Commons metadata for culture lead images
import json, re, urllib.request, urllib.parse, time
r = json.load(open('/home/user/build/culture/raw.json'))
UA = {'User-Agent': 'WorldMapTrainer-builder/1.0 (educational geography site)'}
files = {}
for k, d in r.items():
    if 'ultur' not in d.get('title', '') or k in ('ES-CE', 'IC'): continue
    im = (d.get('originalimage') or {}).get('source', '')
    if not im or '/commons/' not in im: continue
    f = urllib.parse.unquote(im.split('?')[0].split('/')[-1] if '/thumb/' not in im else im.split('?')[0].split('/')[-2])
    files[k] = f
meta = {}
names = sorted(set(files.values()))
for i in range(0, len(names), 40):
    q = urllib.parse.urlencode({'action': 'query', 'titles': '|'.join('File:' + n for n in names[i:i + 40]), 'prop': 'imageinfo', 'iiprop': 'extmetadata|mime|url|size', 'iiurlwidth': 900, 'format': 'json', 'formatversion': 2})
    j = json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers=UA), timeout=60))
    norm = {x['to']: x['from'] for x in j['query'].get('normalized', [])}
    for p in j['query']['pages']:
        ii = (p.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata', {})
        g = lambda key: re.sub(r'<[^>]+>', '', (em.get(key) or {}).get('value', '')).strip()
        meta[p['title'][5:]] = {'mime': ii.get('mime'), 'thumb': ii.get('thumburl'), 'w': ii.get('width'), 'desc': g('ImageDescription')[:300], 'artist': g('Artist')[:120], 'lic': g('LicenseShortName'), 'date': g('DateTimeOriginal')[:40],
            'coord': [g('GPSLatitude'), g('GPSLongitude')] if g('GPSLatitude') else [], 'cats': g('Categories').split('|')}
    time.sleep(1)
out = {k: dict(file=f, **meta.get(f.replace('_', ' '), meta.get(f, {}))) for k, f in files.items()}
json.dump(out, open('/home/user/build/culture/imgmeta.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), sum(1 for v in out.values() if v.get('mime')))
