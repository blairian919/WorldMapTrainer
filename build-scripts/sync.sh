#!/bin/bash
# Copy the artifact site into the GitHub repo, adding the privacy-policy footer link.
set -e
cd /home/user/site && cp -r ./*.json ./*.html capitals /home/user/worldmaptrainer/ && [ ! -d culture ] || cp -r culture /home/user/worldmaptrainer/
python3 - <<'PY'
p='/home/user/worldmaptrainer/index.html'; s=open(p).read()
i=s.index('<footer>'); j=s.index('</footer>',i)
if 'privacy.html' not in s[i:j]: s=s[:j]+' <a href="privacy.html">Privacy policy</a>'+s[j:]
open(p,'w').write(s)
PY
cp /home/user/build/scripts/*.mjs /home/user/build/scripts/*.py /home/user/build/scripts/*.sh /home/user/worldmaptrainer/build-scripts/ 2>/dev/null || true
python3 - <<'PY'
p='/home/user/worldmaptrainer/index.html'; s=open(p).read()
tag='<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4727400845927617" crossorigin="anonymous"></script>'
if 'ca-pub-4727400845927617' not in s: s=s.replace('</head>', tag+'\n</head>',1)
open(p,'w').write(s)
PY
echo "google.com, pub-4727400845927617, DIRECT, f08c47fec0942fa0" > /home/user/worldmaptrainer/ads.txt
