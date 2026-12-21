# Turn the repo's index.html back into the artifact's version (undo sync.sh additions)
import sys
s = open(sys.argv[1]).read()
s = s.replace(' <a href="privacy.html">Privacy policy</a>', '', 1)
s = s.replace('<meta name="google-adsense-account" content="ca-pub-4727400845927617">\n<script src="ads.js"></script>\n', '', 1)
s = s.replace('<script type="module" src="auth.js"></script>\n', '', 1)
s = __import__('re').sub(r"<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->\n", '', s, count=1, flags=__import__('re').S)
open(sys.argv[2], 'w').write(s)
