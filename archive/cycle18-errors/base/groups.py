def cases(r):
    for k in range(70):
        n=r.choice([0,1,2,6,25]); m=r.choice([0,1,n,2*n]) if n else 0
        e=[r.randrange(n) for _ in range(2*m)]; bad=r.random()<.12
        if bad: e+=r.choice([[0],[n,0],[0,n+5]])
        if bad: yield 'group_points',[('in','u32',e),('out','u32',[9]*n)],-1,[[9]*n]; continue
        l=list(range(n))
        for a,b in zip(e[::2],e[1::2]):
            x,y=l[a],l[b]; l=[min(x,y) if v in(x,y) else v for v in l]
        yield 'group_points',[('in','u32',e),('out','u32',[9]*n)],len(set(l)),[l]
