import subprocess,sys,pathlib,collections
from concurrent.futures import ThreadPoolExecutor
F=sorted(p for d in('tests','examples') for p in pathlib.Path('/home/user/NewLang_Compiler',d).rglob('*') if p.suffix in('.nl','.pank'))
def r(k,p):
    o=[]
    for f in(['--check'],[]):
        q=subprocess.run([k,*f,str(p)],capture_output=True,text=True); e=q.stderr; o.append((q.returncode,e[e.find('[')+1:e.find(']')] if q.returncode else ''))
    return o
with ThreadPoolExecutor(4) as x: A,B=[list(x.map(lambda p:r(k,p),F)) for k in sys.argv[1:3]]
n=0;c=collections.Counter()
for p,a,b in zip(F,A,B):
    if a!=b: n+=1; c[(str(a),str(b))]+=1; print(p.relative_to('/home/user/NewLang_Compiler'),a,b)if c[(str(a),str(b))]<4 else 0
print(len(F),'changed',n)
