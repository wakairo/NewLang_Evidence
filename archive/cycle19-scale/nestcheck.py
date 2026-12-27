# nestcheck.py COMPILER BASE SEED COUNT OUTDIR: the programs of cycle18-arith/nestrand.py, --check only, with the time of each; no native run
import sys,time; from concurrent.futures import ProcessPoolExecutor
s=open('../cycle18-arith/nestrand.py').read(); s=s[:s.rindex('main()')]; exec(s)
C,B,seed,n,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
r=random.Random(seed); js=[]
for i in range(n):
    L=G(r).loop(['n','m'],r.choice((1,1,2))); js.append((i,L,'fn f(s: span<write,u8>, n: usize, m: usize) -> usize {\n    '+show(L,'    ','outer')+'\n}\n'))
pathlib.Path(out).mkdir(exist_ok=True)
def one(j):
    p=pathlib.Path(out)/f'{seed}-{j[0]}.nl'; p.write_text(j[2]); t=time.time(); a=check(C,p); t1=time.time(); b=check(B,p); t2=time.time()
    w=bad(j[1]) if a=='accepted' else None
    if not(a!='accepted'==b or w is not None or t1-t>5): p.unlink()
    return j[0],a,b,w,t1-t,t2-t1
R=[]
with ProcessPoolExecutor(4) as ex:
    for x in ex.map(one,js): R.append(x)
A='accepted'
print('seed',seed,n,'accepted',sum(x[1]==A for x in R),'base',sum(x[2]==A for x in R),'new',sum(x[1]==A!=x[2] for x in R),'LOST',[x for x in R if x[1]!=A==x[2]],'FALSE',[x for x in R if x[3] is not None])
print('sum s',round(sum(x[4] for x in R)),round(sum(x[5] for x in R)),'slowest',sorted(((round(x[4],1),round(x[5],1),x[0],x[1],x[2]) for x in R),reverse=True)[:8])
