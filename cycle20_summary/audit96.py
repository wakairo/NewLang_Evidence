import sys,os,json,subprocess,collections,time
from concurrent.futures import ThreadPoolExecutor
nc=sys.argv[1]; files=[l.strip() for l in open(sys.argv[2])]; out=sys.argv[3]
def run(f):
    t=time.time()
    try: a=subprocess.run([nc,'--audit-summaries',f],capture_output=True,timeout=300)
    except subprocess.TimeoutExpired: return f,None,None,None,300
    b=subprocess.run(['/home/user/w/d18/c19/newlangc','--check',f],capture_output=True)
    if (b.returncode,b.stderr)!=(a.returncode,a.stderr): differ.append((f,b.returncode,a.returncode))
    return f,a.returncode,a.stdout,a.stderr,time.time()-t
tot=collections.Counter(); R={k:collections.Counter() for k in('unused','refused','stopped','wrong','open','denied')}
bad=[];differ=[];finalwrong=[];codes=collections.Counter();fun=collections.Counter()
with ThreadPoolExecutor(4) as ex, open(out,'w') as o:
    for f,rc,so,se,t in ex.map(run,files):
        codes[rc]+=1
        if rc is None or rc not in(0,1,3,4,5): bad.append((f,rc)); continue
        L=so.decode().splitlines()
        if not L: continue
        for l in L[:-1]:
            j=json.loads(l)
            if 'function' in j and 'collected' in j: fun[j['unused']]+=1
        j=json.loads(L[-1])
        s=sum(j[k][r] for k in('unused','refused','stopped') for r in j[k])+j['compared']
        if s!=j['calls']: bad.append((f,'sum',s,j['calls']))
        for k,v in j.items():
            if isinstance(v,dict): R[k].update(v)
            else: tot[k]+=v
        if j['wrong'] or (rc and j['denied']): finalwrong.append((f,rc,j['wrong'],j['denied']))
        if j['wrong'] or j['open'] or j['denied']: o.write(json.dumps([f,rc,j['wrong'],j['denied'],j['open']])+'\n')
print(codes);print(dict(tot))
for k in R: print(k,sum(R[k].values()),R[k].most_common(40))
print('functions',fun.most_common()); print('bad',len(bad),bad[:20])

print('verdict or diagnostics differ from main --check',len(differ),differ[:20]);print('WRONG files',len(finalwrong),finalwrong[:20])
