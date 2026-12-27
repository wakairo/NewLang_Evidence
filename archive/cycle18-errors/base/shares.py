def cases(r):
    M=2**64-1
    for _ in range(80):
        n=r.randint(1,4); m=[r.choice([0,5,100,M,r.randrange(1000)]) for _ in range(n)]; p=[r.choice([0,1,3,7]) for _ in range(n)]
        o=[x for _ in range(r.randint(0,8)) for x in(r.randrange(n+(r.random()<.1)),r.randrange(n),r.choice([0,0,1,5,99,M]))]
        a=m[:];q=p[:];bad=0;mv=0
        for i in range(0,len(o),3):
            f,t,k=o[i:i+3]
            if f>=n or t>=n: bad+=1; continue
            if k==0:
                q[f]=0
                if q[t]==0: bad+=1; continue
                k=a[f]//q[t]
            if k>a[f]: bad+=1; continue
            if f!=t and a[t]>M-k: bad+=1; continue
            a[f]-=k; a[t]+=k; mv+=1
        yield 'shares',[('out','u64',m),('in','u64',p),('in','u64',o),('ref','u64',9)],bad,[a,[mv]]
