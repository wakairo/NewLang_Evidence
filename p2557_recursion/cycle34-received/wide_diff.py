"""wide_diff.py START N COMPILER...: wide69 programs, whole and split; only --check and the C. Prints mismatches, internals, codes."""
import sys,collections,subprocess,tempfile,re
import os; sys.path.insert(0,os.environ['F2665']); import wide69
from concurrent.futures import ThreadPoolExecutor
s0,N=int(sys.argv[1]),int(sys.argv[2]); ks=sys.argv[3:]
def one(s):
    o=[]
    for cut in (False,True):
        x=wide69.prog(s,cut)
        if not x or len(x[0])>16000 or (cut and not x[2]): continue
        with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
            open(d+'/x.nl','w').write(x[0]); R=[]
            for k in ks:
                a=subprocess.run([k,'--check',d+'/x.nl'],capture_output=True,text=True); b=subprocess.run([k,'--emit-c-library',d+'/o',d+'/x.nl'],capture_output=True,text=True)
                g=lambda e:(re.search(r'\[([A-Z0-9-]+)\]',e) or ['',''])[1] if e else ''
                R.append((a.returncode,b.returncode,g(a.stderr) if a.returncode else '',g(b.stderr) if b.returncode else ''))
        o.append((s,cut,x[1],R))
    return o
if __name__=='__main__':
    C=collections.defaultdict(list)
    with ThreadPoolExecutor(4) as p:
        for o in p.map(one,range(s0,s0+N)):
            for s,cut,bad,R in o:
                w='cut ' if cut else 'whole '
                for i,(a,b,g,h) in enumerate(R):
                    C[f'{i} {w}'+('ok' if a==0 else g)].append(s)
                    if (a==0)!=(b==0): C[f'{i} {w}MISMATCH {g}/{h}'].append(s)
                if len(R)>1 and (R[0][0]==0)!=(R[1][0]==0): C[f'CHANGED {w}{R[0][2]} -> {R[1][2]}'].append(s)
    for k,v in sorted(C.items()): print(k,len(v),v[:5])
