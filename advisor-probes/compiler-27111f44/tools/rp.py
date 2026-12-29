import json,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
old={}
for l in open('reg.jsonl'):
    r=json.loads(l)
    if r['v']=='new': old[r['h']]=(r['rc'],r['d'])
import re
def one(h):
    try: p=subprocess.run(['/home/user/b-pat/newlangc','--check',f'in/{h}.nl'],capture_output=True,text=True,errors='replace',timeout=30)
    except subprocess.TimeoutExpired: return h,('TO',[])
    return h,(p.returncode,re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',p.stderr)[:1])
hs=[h for h in old if 'loop' in open(f'in/{h}.nl',errors='replace').read() and re.search('LifetimeDomain|lifetime_domain|HeapArray|struct',open(f'in/{h}.nl',errors='replace').read())]
C=collections.Counter()
with ThreadPoolExecutor(4) as ex:
    for h,n in ex.map(one,hs):
        C[old[h][0],n[0],old[h][1]==n[1]]+=1
print(len(hs),C)
