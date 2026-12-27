import sys,collections,re; sys.path.insert(0,'.')
from crand import make,chk,DD
from concurrent.futures import ProcessPoolExecutor
K=['/tmp/m6-b/newlangc','/tmp/c80n-b/newlangc','/tmp/s1-b/newlangc','/tmp/s5-b/newlangc']
def f(i):
    ok,_=make(i); ok=re.sub(r'\b(u8|u16)\b(?= =)',r'\1v',ok); return i,[chk(k,ok) for k in K],ok[len(DD):]
c=collections.Counter()
with ProcessPoolExecutor(4) as ex:
    for i,r,t in ex.map(f,range(130000,134000),chunksize=20):
        c['旧mainが受理']+=r[0]=='OK'
        if r[0]=='OK':
            for k,x in zip(('main','7695','afb6'),r[1:]):
                if x!='OK': c[k,x]+=1
            if r[3] not in('OK','P10-RESERVED-NAME'): print(i,r,len(t)); open(f'/tmp/w/lost-{i}.nl','w').write(DD+t)
print(c)
