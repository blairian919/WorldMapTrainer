# Merge culture summaries + verified photos into the site's culture.json and culture/ folder
import json, os, re, shutil
from PIL import Image
r = json.load(open('/home/user/build/culture/raw.json')); sec = json.load(open('/home/user/build/culture/sections.json'))
m = json.load(open('/home/user/build/culture/imgmeta.json')); ok = set(json.load(open('/home/user/build/culture/imgok.json')))
SITE = '/home/user/worldmaptrainer'; os.makedirs(SITE + '/culture', exist_ok=True)
out = {}
for k, d in r.items():
    if 'ultur' in d.get('title', '') and d.get('type') == 'standard' and k not in ('ES-CE', 'IC') and len(d.get('extract', '')) > 120:
        e = {'title': d['title'], 'extract': d['extract']}
        src = '/home/user/build/culture/img/' + k.replace(':', '-') + '.jpg'
        if k in ok and os.path.exists(src):
            mm = m[k]; credit = re.sub(r'\s+', ' ', mm.get('artist') or 'Unknown author').strip()[:80]
            e['img'] = {'file': mm['file'].replace('_', ' '), 'credit': credit, 'license': mm.get('lic', '')}
            im = Image.open(src); im.thumbnail((640, 640)); im.save(SITE + '/culture/' + os.path.basename(src), quality=72, optimize=True)
        out[k] = e
    elif k in sec:
        s = sec[k]; out[k] = {'title': s['page'] + '#' + s['title'].split(' § ')[1].replace(' ', '_'), 'extract': s['extract']}
json.dump(out, open(SITE + '/culture.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'summaries,', sum('img' in v for v in out.values()), 'photos,', sum(k.startswith('s:') for k in out), 'states')
