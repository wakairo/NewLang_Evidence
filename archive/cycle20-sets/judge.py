"""judge.py CANDIDATE BASE SEEDS.json OUTDIR [--part nest|arith|mix|bools|recref ...]: one set of random seeds against one version, the parts side by side.
SEEDS.json holds one seed for each part. The output goes to OUTDIR only, because it names the seeds; the counts are what is published."""
import sys,json,subprocess,pathlib,time
H=pathlib.Path(__file__).resolve().parent; A=sys.argv[1:]; P=A[A.index('--part')+1:] if '--part' in A else ['nest','arith','mix','bools','recref']
c,b,s,o=A[0],A[1],json.load(open(A[2])),pathlib.Path(A[3]).resolve(); o.mkdir(parents=True,exist_ok=True); py=sys.executable; S=lambda k:str(s[k])
J=dict(nest=(H.parent/'cycle19-scale',[py,'nestcheck.py',c,b,S('nest'),'4000',str(o/'nest')]),arith=(H.parent/'cycle18-arith',[py,'arithrand.py',c,S('arith'),'2000',b]),
       mix=(H.parent/'cycle19-scale',[py,'mix.py',c,S('mix'),'300',b,'--jobs','2']),bools=(H,[py,'bools.py',c,S('bools'),'2000','--base',b,'--jobs','2']),recref=(H,[py,'recref.py',c,S('recref'),'1000','--base',b,'--jobs','2']))
def go(names):
    R=[(k,time.time(),subprocess.Popen(J[k][1],cwd=J[k][0],stdout=open(o/f'{k}.txt','w'),stderr=subprocess.STDOUT)) for k in names]
    for k,t,p in R: p.wait(); print(k,'exit',p.returncode,flush=True)
go([k for k in P if k=='nest']); rest=[k for k in P if k!='nest']; go(rest[:2]); go(rest[2:])      # nest keeps the four cores for its times
