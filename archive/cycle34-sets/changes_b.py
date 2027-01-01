"""changes_b.py NEWLANGC ASSURANCE.py > ANSWERS.tsv: runs the pairs of changes.py through Track B's tool (#2677) and writes the answers for changes.py --judge.
NEWLANGC has --assurance. The other compiler of the `tool` pairs is a copy with one byte more. (bb4f2eae was judged with the version of this file in 37ee405e.) The proof outside the compiler is pinned to sum/answer in the old record. All rows of B with the same function and guarantee are taken (with the same ground where there is one); a refused version answers unknown."""
import sys,os,json,shutil,subprocess,tempfile,pathlib
from concurrent.futures import ThreadPoolExecutor
import changes as X
CC='--cc' in open(sys.argv[2]).read()   # the C compiler, if the tool takes it
N,T=map(os.path.abspath,sys.argv[1:3]); D=pathlib.Path(tempfile.mkdtemp()); M=D/'newer'; shutil.copy(N,M); open(M,'ab').write(b'\0')
def run(*a,d): return subprocess.run([sys.executable,T,*map(str,a)],cwd=d,capture_output=True,text=True)
def one(j):
    n,x,b,a=j; d=D/n; d.mkdir(); out=[]
    for s,v in(('b',b),('a',a)): (d/(s+'.nl')).write_text(v['unit']); v['promise'] is None or (d/(s+'.h')).write_text(v['promise'])
    new=M if 'sha256 a11a' not in a['setting'] else N; mode=lambda v,q:(['--contracts','assume'] if 'assume' in v['setting'] else [])+(['--contract',q] if v['promise'] is not None else [])+(['--cc','gcc -O2' if 'gcc 14.2' in v['setting'] else 'clang -O2' if shutil.which('clang') else '/usr/bin/gcc -O2'] if CC else [])
    r=run('record',N,'b.nl',*mode(b,'b.h'),d=d); (d/'old.json').write_text(r.stdout); out.clear(); (d/'proof.txt').write_text(b['proof'])
    p=json.loads(run('pin','old.json','sum','answer','--proof','proof.txt',d=d).stdout) if x['unit']=='S' else None; (d/'p.json').write_text(json.dumps([p] if p else []))
    (d/'proof.txt').write_text(a['proof']) if a['proof'] else (d/'proof.txt').unlink()
    r=run('diff','old.json',new,'a.nl','--json','--proofs','p.json',*mode(a,'a.h'),d=d)
    if r.returncode: return [f'{n}\tFAILED\t{r.stderr[-300:]!r}\n']
    J=json.loads(r.stdout); R=J['rows']+J['lost']; by={q['id']:q for q in R}; ext=lambda q:q['operation']=='extern'
    for e in X.expect(x):
        if e['guarantee']=='answer':
            pr=J.get('proofs') or [dict(after='expired')]; out.append((n,e['function'],'answer',e['ground'],pr[0]['after'],'')); continue
        g=[q for q in R if q['function'] in(e['function'],e['before']) and q['guarantee']==e['guarantee']]; same=[q for q in g if q['ground']==e['ground']]; g=same or g
        for q in g: out.append((n,e['function'],e['guarantee'],e['ground'],q['after'],','.join(sorted({f"{by[i]['function']}:{'external' if ext(by[i]) else by[i]['ground']}" for i in q['premises'] if i in by}))))
    return ['\t'.join(o)+'\n' for o in out]
try:
    for r in ThreadPoolExecutor(4).map(one,X.pairs()): sys.stdout.writelines(r)
finally: shutil.rmtree(D)
