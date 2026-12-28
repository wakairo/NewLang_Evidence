import sys,re,subprocess,random,json,collections
A='/tmp/tm/archive'; sys.path[:0]=[A+'/cycle19-scale',A+'/cycle20-summary']
from concurrent.futures import ProcessPoolExecutor
K=dict(b='/tmp/t1-b/newlangc',m='/tmp/c/main-b/newlangc',v='/tmp/c/m4-b/newlangc')
def text(g,s):
    if g=='mix':
        import mix; return mix.G(random.Random(s)).program()
    import refs; return refs.make(s,g=='refs-big')[0]
def one(a):
    g,s=a; t=text(g,s); f=f'/tmp/w/n33/{g}-{s}.nl'; open(f,'w').write(t); r={}
    for k,x in list(K.items()):
        q=subprocess.run([x,'--check',f],capture_output=True,text=True); r[k]=(q.returncode,sorted(re.findall(r':(\d+):(\d+)-(\d+):(\d+): note\[UNENTERED-ARM\]: (.*)',q.stderr)))
    return g,s,r
if __name__=='__main__':
    import os; os.makedirs('/tmp/w/n33',exist_ok=True); g=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3]); out=[]; n=collections.Counter()
    with ProcessPoolExecutor(3) as ex:
        for g,s,r in ex.map(one,[(g,i) for i in range(a,b)],chunksize=20):
            for k in r: n[k,'注意']+=len(r[k][1]); n[k,'通る']+=r[k][0]==0
            if r['b']!=r['m'] or r['m']!=r['v']: out.append((g,s,r))
    json.dump(out,open(f'/tmp/w/n33/{g}-t1.json','w')); print(g,len(out),dict(n))
