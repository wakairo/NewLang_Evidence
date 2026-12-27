import json,sys
from collections import Counter
c=Counter()
for p in sys.argv[1:]:
  for f,a,b in json.load(open(p)):
    if a[0]==b[0] and a[1:3]==b[1:3]: continue
    k=('C differs' if a[0]==b[0]==0 else (a[1] or 'ok').split(': ',1)[-1][:110]+'  =>  '+(b[1] or 'ok').split(': ',1)[-1][:110])
    c[k]+=1
    if c[k]<=2: print(f,k[:60])
for k,v in c.most_common(): print(v,k)
