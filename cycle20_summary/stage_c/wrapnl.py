#!/usr/bin/python3 -S
import sys,os
for a in sys.argv[1:]:
    if a.endswith('.nl'):
        try:
            d=open(a,'rb').read()
            import hashlib
            p='/tmp/rec/'+hashlib.md5(d).hexdigest()+'.nl'
            if not os.path.exists(p): open(p,'wb').write(d)
        except OSError: pass
os.execv('/home/user/w/d18/kt/newlangc.real',[sys.argv[0]]+sys.argv[1:])
