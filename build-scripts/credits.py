# Photo credits from Wikimedia Commons; writes site/capinfo.json for photos that exist
import json, re, time, urllib.request, urllib.parse, html, os
caps = json.load(open('/home/user/build/capimg.json'))
UA = {'User-Agent': 'geo-learning-site-builder/1.0 (educational map site build)'}
files = {}
for cc, e in caps.items():
    m = re.search(r'/wikipedia/commons/thumb/.+?/([^/]+)/\d+px-', e['thumb'])
    if m: files[cc] = urllib.parse.unquote(m.group(1)).replace('_', ' ')
meta = {}
names = sorted(set(files.values()))
for i in range(0, len(names), 40):
    q = urllib.parse.urlencode({'action': 'query', 'titles': '|'.join('File:' + n for n in names[i:i+40]), 'prop': 'imageinfo', 'iiprop': 'extmetadata', 'iiextmetadatafilter': 'Artist|LicenseShortName', 'format': 'json'})
    for a in range(8):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + q, headers=UA), timeout=30)); break
        except Exception as err:
            time.sleep(15)
    norm = {x['to']: x['from'] for x in d['query'].get('normalized', [])}
    for p in d['query']['pages'].values():
        md = (p.get('imageinfo') or [{}])[0].get('extmetadata', {})
        artist = html.unescape(re.sub(r'<[^>]+>', '', md.get('Artist', {}).get('value', ''))).strip()
        artist = re.sub(r'\s+', ' ', artist)
        artist = re.sub(r'^(photo(graph)?\s*(by)?\s*:?\s*)', '', artist, flags=re.I)[:80]
        meta[p['title'][5:]] = {'credit': artist or 'Unknown author', 'license': md.get('LicenseShortName', {}).get('value', '')}
    time.sleep(3)
out = {}
for cc, n in files.items():
    if not os.path.exists(f'/home/user/site/capitals/{cc}.jpg'): continue
    m = meta.get(n)
    if not m: continue
    out[cc] = {'city': caps[cc]['city'], 'file': n.replace(' ', '_'), 'credit': m['credit'], 'license': m['license']}
json.dump(out, open('/home/user/site/capinfo.json', 'w'), ensure_ascii=False)
print('credits', len(meta), 'photos', len(out))
