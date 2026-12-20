import json, sys, time, urllib.request, urllib.parse
UA = {'User-Agent': 'geo-learning-site-builder/1.0 (educational map site build)', 'Accept': 'application/sparql-results+json'}
def sparql(q, tries=6):
    url = 'https://query.wikidata.org/sparql?' + urllib.parse.urlencode({'query': q})
    for a in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=70))['results']['bindings']
        except urllib.error.HTTPError as e:
            print('http', e.code, file=sys.stderr, flush=True)
            if e.code in (500, 502, 504) and a >= 1: return None   # timeout: caller retries with a narrower query
            time.sleep(20 + 20 * a)
        except Exception as e: print('err', str(e)[:80], file=sys.stderr, flush=True); time.sleep(15)
    return None
