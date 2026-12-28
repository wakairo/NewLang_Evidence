"""Programs that the checker of today refuses: would the records alone let any of them pass?"""
import sys
from uses import *
ck=Checker('newlangc','/tmp/uses-refused'); tot=ref=0
for p in sys.argv[1:]:
    try: u=Uses(open(p).read(),ck)
    except Exception as e: print('skip',p,e); continue
    v=ck(u.src); tot+=1
    if v[0]: continue
    ref+=1
    if '(syntax)' in v[1] or '(name)' in v[1]: continue
    try: bad=[n for n in u.nodes() if u.record(n) is None]
    except Exception as e: print('error',p,e); continue
    print(p.split('/')[-2:],'functions refused alone:',bad,'| today:',v[1][:110]) if not bad else None
print(tot,'programs',ref,'refused today')
