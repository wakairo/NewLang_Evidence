import subprocess,re,collections,glob,os,json,sys,hashlib
from concurrent.futures import ThreadPoolExecutor
CAP,comps=sys.argv[1],sys.argv[2:]
T=collections.defaultdict(set)
for l in glob.glob(CAP+'/log-*'):
    for x in open(l): T[x.split()[0]].add(os.path.basename(l)[4:])
def one(k):
    f=f'{CAP}/{k}.nl'; R=[]
    for c in comps:
        q=subprocess.run([c,'--check',f],capture_output=True); m=re.search(rb'\[([A-Z0-9-]+)\]',q.stderr); pos=re.search(rb':(\d+:\d+)-',q.stderr)
        r=[q.returncode,m[1].decode() if m else '-',pos[1].decode() if pos else '']
        if not q.returncode:
            e=subprocess.run([c,f],capture_output=True); m=re.search(rb'\[([A-Z0-9-]+)\]',e.stderr); r+=[e.returncode,m[1].decode() if m else '-',hashlib.md5(e.stdout).hexdigest()[:8]]
        else: r+=['','','']
        R.append(r)
    return R
K=sorted(k for k in T if os.path.exists(f'{CAP}/{k}.nl'))
with ThreadPoolExecutor(2) as p: R=list(p.map(one,K))
def cl(a,b):
    if a==b: return 'same'
    if a[0]==0 and b[0]: return 'CHECK accepted -> refused'
    if a[0] and b[0]==0: return 'CHECK refused -> accepted'+(' (C17 refused)' if b[3] else '')
    if a[0]: return 'other code' if a[1]!=b[1] else 'other position'
    if a[3] and not b[3]: return 'C17 refused -> accepted'
    if b[3] and not a[3]: return 'C17 accepted -> refused'
    return 'other C' if a[5]!=b[5] else 'other C17 code'
for j in range(1,len(comps)):
    C=collections.defaultdict(collections.Counter)
    for k,r in zip(K,R):
        for t in T[k]: C[cl(r[0],r[j])][t]+=1
    print('==',comps[0],'to',comps[j],len(K),'inputs', dict(collections.Counter(cl(r[0],r[j]) for r in R)))
    for c in sorted(C): print('  ',c,dict(C[c]))
json.dump({k:[sorted(T[k]),r] for k,r in zip(K,R)},open(sys.argv[1]+'.json','w'))
