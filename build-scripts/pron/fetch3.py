exec(open('/tmp/pron/fetch2.py').read().split("R='/tmp/repo/'")[0])
cm=json.load(open('/tmp/pron/capmap.json'))
fetch([v for v in cm.values() if v]); fetch(['Template:Respell/doc','Template:IPAc-en/doc'])
print(len(L))
