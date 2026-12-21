import json,re,unicodedata
C=json.load(open('/tmp/repo/countries.json')); W=json.load(open('/tmp/src/wp.json'))
def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r',\s*the$','',s.strip()); s=re.sub(r'^the ','',s)
    return re.sub(r'[^a-z]','',s)
byname={}
for k,c in C.items():
    for n in [c['name'],c.get('official',''),W.get(k,{}).get('title','')]:
        if n: byname.setdefault(norm(n),k)
alias={'burma':'MM','korearepublicof':'KR','republicofkorea':'KR','naoero':'NR','czechia':'CZ','eswatini':'SZ','turkey':'TR','turkiye':'TR','unitedstatesofamerica':'US','palestinianterritories':'PS','congorepublic':'CG','republicofthecongo':'CG','democraticrepublicofthecongo':'CD','holysee':'VA','cotedivoire':'CI','ivorycoast':'CI','caboverde':'CV','timorleste':'TL','micronesia':'FM','bahamas':'BS','gambia':'GM','macau':'MO','laos':'LA','vietnam':'VN','syria':'SY','iran':'IR','russia':'RU','bolivia':'BO','venezuela':'VE','tanzania':'TZ','moldova':'MD','brunei':'BN','northkorea':'KP','southkorea':'KR','georgia':'GE'}
def code(n):
    x=norm(n); return alias.get(x) or byname.get(x)
# Office of the Historian
oh={}
for line in open('/tmp/src/oh.txt'):
    n,s=line.strip().split('|'); 
    if n.endswith('*'): continue
    k=code(n.replace('Republic of Korea (South Korea)','South Korea'))
    if k: oh[k]=f'https://history.state.gov/countries/{s}'
    else: print('OH unmatched',n)
# Cultural Atlas
ca={}
for line in open('/tmp/src/ca.txt'):
    n,p=line.strip().split('|'); k=code(n)
    if k: ca[k]='https://theculturalatlas.org'+p
    else: print('CA unmatched',n)
# LoC
loc={}
for n in open('/tmp/src/loclist.txt').read().split('\n'):
    if not n: continue
    k=code(n)
    if k: loc[k]=n
    else: print('LOC unmatched',n)
carib=['JM','TT','BB','BS','GD','DM','LC','VC','AG','KN']
for k in carib: loc.setdefault(k,'Caribbean Islands (regional study)')
nonwhc={'TW','XK'}
indep=[k for k,c in C.items() if (c.get('independent') or c.get('un') or k in('VA','PS','CK','NU')) and k not in nonwhc and '-' not in k]
