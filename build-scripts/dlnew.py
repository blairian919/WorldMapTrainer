import sys, time, urllib.request
UA = {'User-Agent': 'geo-learning-site-builder/1.0 (educational map site build)'}
items = [l.split(' ', 1) for l in sys.argv[1:]]
for k, path in items:
    url = 'https://upload.wikimedia.org/wikipedia/commons/thumb/' + path
    for a in range(6):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            open(f'/tmp/capnew/{k}.raw', 'wb').write(data); print(k, len(data)); break
        except Exception as e:
            print(k, 'retry', e); time.sleep(15)
    time.sleep(11)
