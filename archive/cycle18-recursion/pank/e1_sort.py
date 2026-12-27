def cases(r):
    for k in range(60):
        n=r.choice([0,1,2,3,9,40]); a=[r.choice([r.randrange(-5,5),-2**31,2**31-1,r.randrange(-1000,1000)]) for _ in range(n)]
        yield 'quick_sort',[('out','i32',a)],None,[sorted(a)]
