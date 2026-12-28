# accepted programs whose largest inquiry is near or over the limit: known shapes with other words
import sys; A=sys.argv; SEED=int(A[1]); CNT=int(A[2]); sys.argv=['x','bdbg/newlangc','b19/newlangc','300','4']
s=open('w35/fz2.py').read().split("if __name__")[0]; exec(s)
def variant(i):
    r=random.Random(SEED*1000+i); q=open(f'/tmp/m/w35/q{r.choice([27,169,236])}.nl').read(); tail=q[q.index('fn row('):]
    n=r.randint(2,4); W=['red','blue','green','black','orange']
    gen.W[:]=[w[:r.randint(1,5)] for w in W]; g=gen.make(n,0); gen.W[:]=W
    h=g[:g.index('fn row(')]
    if r.random()<.5:
        # fewer or more plain conditions before the asked place
        tail=tail.replace('        if (!r@ok) { return line; } else { unit };\n','',1) if r.random()<.5 else tail.replace('        if (!r@ok)','        if (at == from) { return line; } else { unit };\n        if (!r@ok)',1)
    return h+tail
def big(i):
    f=f'/tmp/m/w35/h{SEED}-{i}.nl'; open(f,'w').write(variant(i)); a=run(B,f); b=run(X,f)
    if a[2]<100000 and a[:2]==b[:2]: os.remove(f)
    return i,a,b
if __name__=='__main__':
    R=[]
    for x in Pool(4).imap_unordered(big,range(CNT)):
        R.append(x)
        if (x[1][0]==0 and x[1][2]>60000) or x[1][:2]!=x[2][:2]: print(x,flush=True)
    print(len(R),'accepted',sum(x[1][0]==0 for x in R),'largest',sorted((x[1][2] for x in R if x[1][0]==0),reverse=True)[:10])
