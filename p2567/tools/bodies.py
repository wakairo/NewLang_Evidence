import re,sys
from functools import lru_cache
s=re.sub(r'//[^\n]*','',open(sys.argv[1]).read())
parts=re.split(r'(?m)^(?=(?:export\(c\) |unchecked )*(?:extern\(c\) )?fn )',s)
F={}
for p in parts:
    m=re.search(r'\bfn (\w+)',p)
    if m and '{' in p: F[m[1]]=p[p.index('{'):]
C={f:[g for g in re.findall(r'\b(\w+)\(',b) if g in F] for f,b in F.items()}
@lru_cache(None)
def n(f): return 1+sum(n(g) for g in C[f])
@lru_cache(None)
def d(f): return 1+max([d(g) for g in C[f]] or [0])
print(sys.argv[1].split('/')[-1],'functions',len(F),'max calls in one body',max(map(len,C.values())),'sum over definitions',sum(n(f) for f in F))
for f in sorted(F,key=n)[-8:]: print('  ',f,'bodies',n(f),'depth',d(f))
