#!/usr/bin/env python3
"""r2686.py COMPILER [EVIDENCE_REPO] -- the independent R's 62 programs of cycle 35 (#2686) as a regression set.
Read from commit bb76304a (branch archive/cycle35-r2686), not copied. Checks --check and C emission against R's oracle.
The five right programs refused today are named with what the specification says of them (#2596 issuecomment-8302083116).
Exit 1 if a wrong program is accepted, a right one is newly refused, or the two entries disagree.
A refused one that is now accepted is printed as MET: take it out of OPEN after looking at why."""
import sys,json,subprocess,tempfile,pathlib,io,tarfile
from concurrent.futures import ThreadPoolExecutor
AT='bb76304a'; ROOT='cycle35/r2686'
UNWRITTEN='the specification does not write this form (row 33)'; UNMET='promised by section 34, not met (row 34)'
OPEN={'P01-b':('LOCAL-LOAN-PROFILE',UNWRITTEN),'P02-b':('LOCAL-LOAN-PROFILE',UNWRITTEN),'P03-b':('LOCAL-LOAN-PROFILE',UNWRITTEN),
      'P04-b':('LOCAL-LOAN-PROFILE',UNWRITTEN),'P02-a':('P3-UNKNOWN-PROVENANCE',UNMET)}
c=sys.argv[1]; repo=sys.argv[2] if len(sys.argv)>2 else str(pathlib.Path(__file__).resolve().parents[2])
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d); J=[]
    for t in('topic1','topic2'):
        p=f'{ROOT}/{t}/originals'
        b=subprocess.run(['git','-C',repo,'archive',AT,p],stdout=subprocess.PIPE,check=True).stdout
        tarfile.open(fileobj=io.BytesIO(b)).extractall(d,filter='data')
        want={x['identifier']:x['expected'] for x in json.load(open(d/p/'oracle.json'))['cases']}
        J+=[(f,want[f.stem.rsplit('-',1)[0]]) for f in sorted((d/p).glob('*.nl'))]
    def one(j):
        f,w=j; a=subprocess.run([c,'--check',str(f)],capture_output=True,text=True,timeout=120)
        e=subprocess.run([c,'--emit-c-library',str(f.with_suffix('')),str(f)],capture_output=True,text=True,timeout=120)
        return f.stem,w,a.returncode,e.returncode,a.stdout+a.stderr
    with ThreadPoolExecutor(4) as x: R=list(x.map(one,J))
bad=0; n={}
for k,w,a,e,s in R:
    assert a in(0,3) and e in(0,3),(k,a,e,s)
    say=None
    if (a==0)!=(e==0): say='ENTRIES DISAGREE'
    elif w=='reject' and a==0: say='WRONG ACCEPTED'
    elif w=='accept' and a!=0 and not(k in OPEN and OPEN[k][0] in s): say='RIGHT REFUSED'
    if say: bad+=1; print(say,k,s.strip()[:200])
    elif k in OPEN: print('MET' if a==0 else 'open',k,*OPEN[k])
    g=(w,'accepted' if a==0 else 'refused'); n[g]=n.get(g,0)+1
print(len(R),'programs:',', '.join(f'{w} {v} {q}' for (w,v),q in sorted(n.items())),'| new trouble',bad)
sys.exit(bad>0)
