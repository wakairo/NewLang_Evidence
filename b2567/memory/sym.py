# sym.py FILE EXE: live memory at the maximum, by what was copied and who asked
import sys,subprocess,collections
f,exe=sys.argv[1:3]; L=open(f).read().split('\n'); peak=int(L[0].split()[0]); saved=int(L[0].split()[1])
R=[(int(x[0]),int(x[1]),int(x[2]),int(x[3]),x[4:]) for x in (l.split() for l in L[1:] if l)]
pcs=sorted({hex(int(p,16)-1) for r in R for p in r[4]})
o=subprocess.run(['addr2line','-f','-i','-a','-e',exe],input='\n'.join(pcs),capture_output=True,text=True).stdout.split('\n')
M={};cur=None
i=0
while i<len(o):
    if o[i].startswith('0x'): cur=int(o[i],16); M[cur]=[]; i+=1
    elif o[i]: M[cur].append((o[i],o[i+1].split('/')[-1].split(' ')[0])); i+=2
    else: i+=1
def chain(r): return [x for p in r[4] for x in M.get(int(p,16)-1,[])]
if __name__=='__main__':
    print('peak MB',peak>>20,'snapshot',saved>>20)
    leaf=collections.Counter();num=collections.Counter()
    N=int(sys.argv[3]) if len(sys.argv)>3 else 3
    for r in R:
        k=' < '.join(f'{a}:{b.split(":")[-1]}' for a,b in chain(r)[:N]); leaf[k]+=r[0]; num[k]+=r[1]
    for k,v in leaf.most_common(26): print(f'{v/2**20:8.0f} MB {num[k]:8d}  {k}')
