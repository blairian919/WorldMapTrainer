# Make a new ad-free code and print the hash line to add to CODES in ads.js.
import secrets, hashlib, sys
A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
c = sys.argv[1] if len(sys.argv) > 1 else 'MAP-' + ''.join(secrets.choice(A) for _ in range(4)) + '-' + ''.join(secrets.choice(A) for _ in range(4))
n = c.upper().replace('-', '').replace(' ', '')
print(c, hashlib.sha256(('wmt:' + n).encode()).hexdigest())
