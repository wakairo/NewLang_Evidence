"""checkemit.py COMPILER FILES.. or a folder, or chain:SEED:COUNT, places:SEED:COUNT, entry:SEED:COUNT: what --check takes must become C, and what it refuses must not
(a program with `export(c)` by --emit-c-library, one with `main` by --emit-c17-to). Prints the differences."""
import sys,subprocess,tempfile,pathlib,collections,os,re
from concurrent.futures import ThreadPoolExecutor
c=sys.argv[1]; P=[]
for a in sys.argv[2:]:
    m=re.match(r'(chain|places|entry):(\d+):(\d+)$',a)
    if m:
        k=m[1]; sys.argv=['x']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
        if k=='chain': import chain; g=lambda s:chain.make(s)[0]
        elif k=='places': import places; g=lambda s:places.make(s)[1]
        else: import entry; g=lambda s:entry.make(s,False,False)[0]
        P+=[(f'{k}-{s}',g(s)) for s in range(int(m[2])*1000000,int(m[2])*1000000+int(m[3]))]
    else:
        f=pathlib.Path(a); P+=[(str(x),x.read_text(errors='surrogateescape')) for x in (sorted(f.rglob('*.nl')) if f.is_dir() else [f])]
def one(x):
    n,t=x; lib='export(c)' in t; main=re.search(r'\bfn main\(',t)
    if not(lib or main) or 'extern(c)' in t: return n,None,None,''
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w',errors='surrogateescape').write(t); a=subprocess.run([c,'--check','a.nl'],cwd=d,capture_output=True); b=subprocess.run([c,*(['--emit-c-library','l'] if lib else ['--emit-c17-to','o.c']),'a.nl'],cwd=d,capture_output=True,text=True,errors='replace')
        return n,a.returncode,b.returncode,b.stderr.split('\n')[0]
C=collections.Counter()
with ThreadPoolExecutor(3) as x:
    for n,a,b,e in x.map(one,P):
        C['programs' if a is not None else 'no entry']+=1; C['accepted']+=a==0
        if a is not None and (a==0)!=(b==0): C['DIFFERS']+=1; print(n,a,b,e[:160]) if C['DIFFERS']<=8 else 0
print(dict(C))
