import json, sys, time, urllib.request, urllib.parse
UA = {'User-Agent': 'geo-learning-site-builder/1.0 (educational map site build)'}
def api(params):
    q = urllib.parse.urlencode({**params, 'format': 'json'})
    for a in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + q, headers=UA), timeout=30))
        except Exception as e: print('  retry', e, file=sys.stderr); time.sleep(15)
for cat in sys.argv[1:]:
    g = {'generator': 'search', 'gsrsearch': cat[2:] + ' filetype:bitmap', 'gsrnamespace': 6, 'gsrlimit': 20} if cat.startswith('s:') else {'generator': 'categorymembers', 'gcmtitle': 'Category:' + cat, 'gcmtype': 'file', 'gcmlimit': 25}
    d = api({'action': 'query', **g, 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata', 'iiurlwidth': 500, 'iiextmetadatafilter': 'Artist|LicenseShortName|ImageDescription'})
    print('==', cat)
    if not d: print('  (failed)'); continue
    for p in (d.get('query') or {}).get('pages', {}).values():
        ii = p['imageinfo'][0]; md = ii.get('extmetadata', {})
        if not p['title'].lower().endswith(('.jpg', '.jpeg')) or ii['width'] < ii['height']: continue
        print(p['title'][5:90], '|', md.get('LicenseShortName', {}).get('value'), '|', ii['thumburl'])
    time.sleep(8)
