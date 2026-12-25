import carry,arm2,cp,time,collections,runpy,subprocess,concurrent.futures as c
ks=['carried','loop-body','any-arm','part-off','join-one','break-first','variant-any','nested-sum']; t=time.time(); N={}; 
def one(j):
    if time.time()-t>70: return None
    g,s=j; x=g.gen(s)
    if x[1]!='bad': return ()
    return g.__name__,s,[carry.chk('/tmp/mut-'+k,x[0])=='OK' for k in ks]
ex=collections.defaultdict(list); n=collections.Counter()
with c.ThreadPoolExecutor(4) as p:
    for r in p.map(one,[(g,s) for s in range(130000,160000) for g in (carry,arm2)]):
        if r:
            n[r[0]]+=1
            for k,o in zip(ks,r[2]):
                if o: ex[k,r[0]].append(r[1])
print(dict(n)); m=runpy.run_path('/tmp/r3/tests/p2493/relations.py')
for k in ks: print(k,{g:(len(ex[k,g]),ex[k,g][:3]) for g in ('carry','arm2')},'cp',[a for a,s in cp.C.items() if a.endswith('/bad') and carry.chk('/tmp/mut-'+k,s)=='OK'])
