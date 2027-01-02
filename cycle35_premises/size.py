"""size.py NEWLANGC LIST: 定義ごとの要約の大きさ。"""
import json,subprocess,collections,sys
from concurrent.futures import ThreadPoolExecutor
K=sys.argv[1]; L=[l.strip() for l in open(sys.argv[2])]
def one(f):
    try: o=subprocess.run([K,'--audit-summaries',f],capture_output=True,text=True,timeout=60).stdout
    except subprocess.TimeoutExpired: return f,[]
    R=[]
    for x in o.split('\n'):
        if x.startswith('{"function"'):
            d=json.loads(x)
            if d['collected']: R.append((d['function'],len(d['assumed']),sum(a.startswith('no name') or '(no name)' in a for a in d['assumed']),len(d['effects']),len(d.get('relations') or []),d['unused'],d['shown'],[a for a in d['assumed']]))
    return f,R
H=collections.Counter(); E=collections.Counter(); R=collections.Counter(); top=[]; S=collections.Counter(); seen=set()
with ThreadPoolExecutor(3) as ex:
    for f,r in ex.map(one,L):
        for x in r:
            k=(f,x[0])
            if k in seen: continue
            seen.add(k); H[x[1]]+=1; E[x[3]]+=1; R[x[4]]+=1; top.append((x[1],x[3],x[4],f.split('/')[-1],x[0])); S['unused' if x[5] else 'values alone',x[6],'names missing' if x[2] else '']+=1
print('definitions',len(seen)); print('premises',sorted(H.items())); print('effects',sorted(E.items())); print('relations',sorted(R.items())); print(sorted(top,reverse=True)[:6]); print(S)
