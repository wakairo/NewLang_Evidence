import sys,os,subprocess,random,tempfile
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
D='/home/user/NewLang_Compiler/tests/p2455'; BIN,S,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.path.insert(0,D); sys.dont_write_bytecode=True
import forms as m
from programs import failures
tmp=tempfile.mkdtemp()
def job(k):
    st=m.Generator(k).steps; f=f'{tmp}/{k}'; open(f+'.nl','w').write(m.Source(st,seed=k).text)
    r=subprocess.run([BIN,f+'.nl'],capture_output=True)
    if r.returncode: return ('REJECT',k,r.stderr.decode().split(': error')[-1][:120],f)
    open(f+'.c','wb').write(r.stdout)
    g=subprocess.run(['gcc-14','-std=c17','-Wall','-Wextra','-Werror','-Wpedantic','-O2' if k%2 else '-O0','-fsanitize=undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=free',f+'.c',D+'/../p2429/trace.c','-o',f],capture_output=True)
    if g.returncode: return ('CC',k,g.stderr[:300])
    q0=m.simulate(st); pick=set(random.Random(k).sample(range(1,q0.requests+1),min(5,q0.requests))); n=0
    for q,later,fails in [(0,False,lambda r:False),*(x for x in failures(q0.requests) if x[0] in pick)]:
        p=subprocess.run([f],env={'P2429_FAIL':str(q),'P2429_LATER':str(int(later))},capture_output=True); n+=1
        if p.returncode or p.stderr or p.stdout.decode().split()!=m.simulate(st,fails).trace: return ('DIFF',k,q,later,p.returncode,p.stderr[:80],f)
    os.remove(f); os.remove(f+'.c'); return ('native',n,'until (' in str(st) or "'until'" in str(st))
C=Counter(); P=0
with ThreadPoolExecutor(4) as e:
    for r in e.map(job,range(S,S+N)):
        C[r[0]]+=1
        if r[0]=='native': P+=r[1]; C['with until']+=r[2]
        else: C[str(r[2])[:60]]+=1; C[r[0]]<=6 and print(r,flush=True)
print(dict(C),'paths',P)
