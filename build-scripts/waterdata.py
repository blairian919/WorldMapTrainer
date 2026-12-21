# Adds depth/length/flow facts to water.json properties (from Wikidata, fetched to /tmp/wprops.json), with manual fixes.
import json, math, sys
site = sys.argv[1] if len(sys.argv) > 1 else '/home/user/site'
W = json.load(open(f'{site}/water.json')); G = W['objects']['water']['geometries']
P = json.load(open('/tmp/wprops.json')); T = json.load(open('/tmp/wtitles.json')); Q = json.load(open('/tmp/wqids.json'))
def raw(id): return P.get(Q.get(T.get('w:' + id), ''), {})
def num(d, k, s=1):
    try: return float(d[k]) / s
    except Exception: return None
def pt(s):
    s = (s or '').split('|')[0]
    if not s.startswith('Point('): return None
    lon, lat = map(float, s[6:-1].split()); return lon, lat
DIRS = ['North', 'Northeast', 'East', 'Southeast', 'South', 'Southwest', 'West', 'Northwest']
def bearing(a, b):
    (lo1, la1), (lo2, la2) = [(math.radians(x), math.radians(y)) for x, y in (a, b)]
    y = math.sin(lo2 - lo1) * math.cos(la2); x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(lo2 - lo1)
    return DIRS[round(((math.degrees(math.atan2(y, x)) + 360) % 360) / 45) % 8]
FLOW = {'yellow-river': 'East', 'congo': 'West', 'brahmaputra': 'Southeast', 'seine': 'Northwest', 's-o-francisco': 'Northeast', 'tocantins': 'North', 'madeira': 'Northeast'}
ENDS = {}
for k, ids in {
  'Atlantic Ocean': 'amazon mississippi paran- congo niger rhine st-lawrence rio-grande orinoco orange s-o-francisco tocantins elbe loire thames seine vistula uruguay senegal oder magdalena hudson',
  'Mediterranean or Black Sea': 'nile danube dnieper don po rh-ne',
  'Pacific Ocean': 'yangtze yellow-river amur mekong colorado yukon columbia pearl-river-xi- fraser',
  'Indian Ocean': 'murray ganges indus euphrates tigris zambezi irrawaddy limpopo salween godavari',
  'Arctic Ocean': 'yenisey ob lena mackenzie kolyma nelson indigirka',
  'Inland (never reaches the ocean)': 'volga ural amu-darya syr-darya okavango',
  'Another river': 'blue-nile missouri irtysh darling brahmaputra madeira ohio xingu rio-negro tisza ubangi angara',
}.items():
    for i in ids.split(): ENDS[i] = k
INTO = {'volga': 'Caspian Sea', 'yenisey': 'Kara Sea', 'elbe': 'North Sea', 'loire': 'Bay of Biscay', 'oder': 'Baltic Sea', 'yangtze': 'East China Sea', 'euphrates': 'Shatt al-Arab, then the Persian Gulf', 'tigris': 'Shatt al-Arab, then the Persian Gulf', 'dnieper': 'Black Sea', 'tocantins': 'Atlantic Ocean (Marajó Bay)', 'amu-darya': 'Aral Sea (rarely reaches it now)', 'syr-darya': 'Aral Sea', 'okavango': 'Okavango Delta (a desert swamp)', 'colorado': 'Gulf of California (rarely reaches it now)', 'hudson': 'Atlantic Ocean (New York Bay)', 'vistula': 'Baltic Sea', 'paran-': 'Río de la Plata', 'brahmaputra': 'Ganges (Padma)', 'congo': 'Atlantic Ocean', 'seine': 'English Channel', 's-o-francisco': 'Atlantic Ocean', 'yellow-river': 'Bohai Sea', 'madeira': 'Amazon River'}
RIV_FIX = {'mekong': {'dis': 16000}, 's-o-francisco': {'dis': 2943}, 'uruguay': {'dis': 4622}, 'salween': {'basin': 324000}, 'fraser': {'len': 1375}, 'danube': {'nc': 10}}
RESERVOIR = {'lake-mead', 'lake-kariba', 'lake-volta', 'lake-nasser'}
SALT = {'great-salt-lake', 'dead-sea', 'lake-urmia', 'qinghai-lake', 'lake-van', 'lake-eyre', 'aral-sea'}
SLIGHT = {'issyk-kul', 'lake-balkhash', 'lake-turkana'}
LAKE_FIX = {'lake-nasser': {'depth': 130}, 'aral-sea': {'area': None}}
OCEAN = {}
for k, ids in {
  'Pacific Ocean': 'philippine-sea tasman-sea south-china-sea gulf-of-alaska sea-of-okhotsk coral-sea sea-of-japan celebes-sea sulu-sea luzon-strait yellow-sea east-china-sea bering-sea gulf-of-thailand',
  'Atlantic Ocean': 'black-sea caribbean-sea gulf-of-mexico labrador-sea baffin-bay mediterranean-sea bay-of-biscay gulf-of-guinea baltic-sea north-sea irish-sea sargasso-sea tyrrhenian-sea adriatic-sea bay-of-campeche davis-strait norwegian-sea',
  'Indian Ocean': 'bay-of-bengal arabian-sea red-sea persian-gulf mozambique-channel andaman-sea laccadive-sea',
  'Arctic Ocean': 'beaufort-sea chukchi-sea barents-sea kara-sea laptev-sea white-sea greenland-sea hudson-bay',
  'Southern Ocean': 'weddell-sea ross-sea scotia-sea bellingshausen-sea amundsen-sea drake-passage',
  'Between the Pacific and Indian oceans': 'java-sea banda-sea arafura-sea timor-sea',
  'Inland (no ocean outlet)': 'caspian-sea',
}.items():
    for i in ids.split(): OCEAN[i] = k
SEA_FIX = {'philippine-sea': {'depth': 10540}}
WHOLE = {'north-pacific-ocean': 'Pacific', 'south-pacific-ocean': 'Pacific', 'north-atlantic-ocean': 'Atlantic', 'south-atlantic-ocean': 'Atlantic'}
OCEAN_DEPTH = {'south-pacific-ocean': 10882, 'north-atlantic-ocean': 8376, 'south-atlantic-ocean': 8265}
keys = ['len', 'dis', 'basin', 'area', 'depth', 'elev', 'nc', 'flow', 'ends', 'into', 'ltype', 'salt', 'ocean', 'whole']
miss = []
for g in G:
    p = g['properties']; id = g['id']; d = raw(id); t = p['type']
    for k in keys: p.pop(k, None)
    if not d: miss.append(id); continue
    r = lambda v: None if v is None else round(v)
    if t == 'Rivers':
        p.update(len=r(num(d, 'length', 1000)), dis=r(num(d, 'discharge')), basin=r(num(d, 'basin', 1e6)), nc=r(num(d, 'nctry')) or None)
        a, b = pt(d.get('srcs')), pt(d.get('mous'))
        p['flow'] = FLOW.get(id) or (bearing(a, b) if a and b else None)
        p['ends'] = ENDS.get(id)
        p['into'] = INTO.get(id) or (d.get('mouths') or '').split('|')[0] or None
        p.update(RIV_FIX.get(id, {}))
    elif t == 'Lakes':
        p.update(area=r(num(d, 'area', 1e6)), depth=r(num(d, 'depth')), elev=r(num(d, 'elev')), nc=r(num(d, 'nctry')) or None)
        p['ltype'] = 'Reservoir (made by a dam)' if id in RESERVOIR else 'Natural lake'
        p['salt'] = 'Salty' if id in SALT else 'Slightly salty' if id in SLIGHT else 'Fresh water'
        p.update(LAKE_FIX.get(id, {}))
    else:
        p.update(area=r(num(d, 'area', 1e6)), depth=r(num(d, 'depth')))
        if t == 'Oceans':
            if id in WHOLE: p['whole'] = WHOLE[id]
            if id in OCEAN_DEPTH: p['depth'] = OCEAN_DEPTH[id]
        else:
            p['ocean'] = OCEAN.get(id)
            p.update(SEA_FIX.get(id, {}))
    for k in list(p):
        if k in keys and p[k] is None: del p[k]
print('missing', miss)
print('seas w/o ocean', [g['id'] for g in G if g['properties']['type'] == 'Seas, gulfs and bays' and 'ocean' not in g['properties']])
print('rivers w/o flow/ends', [g['id'] for g in G if g['properties']['type'] == 'Rivers' and not ('flow' in g['properties'] and 'ends' in g['properties'])])
json.dump(W, open(f'{site}/water.json', 'w'), ensure_ascii=False, separators=(',', ':'))
