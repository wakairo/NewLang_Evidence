"""Which statement makes the ordinary C route refuse the converted H+T programs?"""
from conv import *
L=[]
for x in R:
    if x[1]!='True' or x[3]!='site2':continue
    t=conv(open('/tmp/m13/'+x[0]).read())
    if t and ch(t,'./nl')[1][:2]=='V1':L.append((x[0],t))
print(len(L))
for f,t in L:
    main=t[t.index('fn main'):]
    print(f,'loops',main.count('loop'),'while',main.count('while'),'fns with loop',sum('loop' in p for p in t[:t.index('fn main')].split('\nfn ')),'HT decl',len(re.findall(r'^struct',t,re.M)))
open('one30.nl','w').write(L[0][1])
