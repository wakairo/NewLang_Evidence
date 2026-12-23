"""usage: bulk.py TESTDIR BIN START N [asan-runtime]  random programs of tests/p2429/programs.py, exact traces"""
import sys,os,subprocess,random,tempfile
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
D,BIN,S,N=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); sys.path.insert(0,D); sys.dont_write_bytecode=True
from programs import *
import programs
if len(sys.argv)>5:
    programs.VALUE.update({'u16':('u16({})','r','u16'),'i64':('i64({})','r','i64'),'Big':('Big {{ n: Node {{ p: u8(1), q: usize(1) }}, w: u16({}) }}','r@w','u16')}); programs.Source.HEAD+='struct Big { n: Node, w: u16 }\n'
tmp=tempfile.mkdtemp()
def job(k):
    st=Generator(k).steps; f=f'{tmp}/{k}'; open(f+'.nl','w').write(Source(st).text)
    r=subprocess.run([BIN,f+'.nl'],capture_output=True)
    if r.returncode: return ('REJECT',k,r.stderr.decode().split(': error')[-1][:120])
    open(f+'.c','wb').write(r.stdout)
    g=subprocess.run(['gcc-14','-std=c17','-Wall','-Wextra','-Werror','-Wpedantic','-O2' if k%2 else '-O0','-fsanitize=undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=free',f+'.c',D+'/trace.c','-o',f],capture_output=True)
    if g.returncode: return ('CC',k,g.stderr[:200])
    m=simulate(st); pick=set(random.Random(k).sample(range(1,m.requests+1),min(7,m.requests))); n=0
    for q,later,fails in [(0,False,lambda r:False),*(x for x in failures(m.requests) if x[0] in pick)]:
        p=subprocess.run([f],env={'P2429_FAIL':str(q),'P2429_LATER':str(int(later))},capture_output=True); n+=1
        if p.returncode or p.stderr or p.stdout.decode().split()!=simulate(st,fails).trace: return ('DIFF',k,q,later,p)
    os.remove(f); os.remove(f+'.c'); return ('native',n,m.requests>0)
C=Counter(); P=0
with ThreadPoolExecutor(4) as e:
    for r in e.map(job,range(S,S+N)):
        C[r[0]]+=1
        if r[0]=='native': P+=r[1]; C['with requests']+=r[2]
        else: print(r,flush=True)
print(dict(C),'paths',P)
