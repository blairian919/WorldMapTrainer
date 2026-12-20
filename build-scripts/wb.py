import json, urllib.request, time, sys
IND = {'gdp': 'NY.GDP.PCAP.PP.CD', 'life': 'SP.DYN.LE00.IN', 'lit': 'SE.ADT.LITR.ZS', 'net': 'IT.NET.USER.ZS', 'urban': 'SP.URB.TOTL.IN.ZS', 'fert': 'SP.DYN.TFRT.IN', 'elec': 'EG.ELC.ACCS.ZS', 'forest': 'AG.LND.FRST.ZS', 'co2': 'EN.GHG.CO2.PC.CE.AR5', 'gdptot': 'NY.GDP.MKTP.CD'}
out = {}
for k, ind in IND.items():
    url = f'https://api.worldbank.org/v2/country/all/indicator/{ind}?format=json&mrnev=1&per_page=500'
    for a in range(4):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'geo-learning-site-builder/1.0'}), timeout=60)); break
        except Exception as e: print(k, 'err', e, file=sys.stderr); time.sleep(5)
    rows = d[1] or []
    n = 0
    for r in rows:
        if r['value'] is None: continue
        out.setdefault(r['countryiso3code'], {})[k] = (r['value'], r['date']); n += 1
    print(k, ind, n, flush=True)
json.dump(out, open('/home/user/build/wb/wb.json', 'w'))
