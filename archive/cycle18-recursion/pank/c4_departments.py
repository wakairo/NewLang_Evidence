def cases(r):
    for k in range(40):
        n=r.choice([0,1,2,5,12]); up=[2**32-1 if i==0 or r.random()<.2 else r.randrange(i) for i in range(n)]
        p=list(range(n)); r.shuffle(p); q=[0]*n
        for i in range(n): q[p[i]]=up[i] if up[i]==2**32-1 else p[up[i]]
        people=[r.choice([0,1,20,2**32-1]) for _ in range(n)]
        def t(i): return people[i]+sum(t(j) for j in range(n) if q[j]==i)
        yield 'totals',[('in','u32',q),('in','u32',people),('out','u64',[7]*n)],None,[[t(i) for i in range(n)]]
