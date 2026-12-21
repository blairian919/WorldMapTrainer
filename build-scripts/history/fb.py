import json, urllib.request, urllib.parse, time, os, sys
UA={'User-Agent':'geo-learning-site-builder/1.0'}
W=json.load(open('/tmp/src/wp.json'))
qids=[v['qid'] for v in W.values() if v['qid']]
fips={}
for i in range(0,len(qids),50):
    u='https://www.wikidata.org/w/api.php?'+urllib.parse.urlencode(dict(action='wbgetentities',ids='|'.join(qids[i:i+50]),props='claims',format='json'))
    for a in range(6):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA))); break
        except Exception as ex: time.sleep(15*(a+1))
    for q,e in d['entities'].items():
        v=e.get('claims',{}).get('P901')
        if v: fips[q]=v[0]['mainsnak']['datavalue']['value'].lower()
    time.sleep(1)
R=['africa','antarctica','australia-oceania','central-america-n-caribbean','central-asia','east-n-southeast-asia','europe','middle-east','north-america','south-america','south-asia']
os.makedirs('/tmp/src/fb',exist_ok=True)
for k,v in W.items():
    g=fips.get(v['qid'])
    if not g: print('nofips',k,file=sys.stderr); continue
    p=f'/tmp/src/fb/{k}.json'
    if os.path.exists(p): continue
    for r in R:
        try:
            b=urllib.request.urlopen(f'https://raw.githubusercontent.com/factbook/factbook.json/master/{r}/{g}.json',timeout=30).read()
            open(p,'wb').write(b); break
        except urllib.error.HTTPError: pass
    else: print('nofile',k,g,file=sys.stderr)
print(len(os.listdir('/tmp/src/fb')))
