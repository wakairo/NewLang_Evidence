def cases(r):
    for k in range(40):
        n=r.randint(1,4); M=r.choice([1,2,97,1000003,2147483647]); f=[r.choice([0,1,r.randrange(2**64)]) for _ in range(n)]; s=[r.randrange(2**64) for _ in range(n)]
        N=r.choice([0,1,2,3,10,77,500]); x=[v%M for v in s]
        while len(x)<=N: x.append(sum(f[i]*x[-1-i] for i in range(n))%M)
        yield 'recurrence',[('in','u64',f),('in','u64',s),N,M],x[N],[]
    yield 'recurrence',[('in','u64',[1]),('in','u64',[1,2]),5,7],2**64-1,[]
    yield 'recurrence',[('in','u64',[1]),('in','u64',[1]),5,0],2**64-1,[]
