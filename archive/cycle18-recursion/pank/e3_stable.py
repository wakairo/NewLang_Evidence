def cases(r):
    for k in range(40):
        n=r.choice([0,1,2,3,7,20]); a=[(r.randrange(-2,3),r.randrange(3),i) for i in range(n)]; w=sorted(a,key=lambda x:x[:2])
        f=lambda q:[v for x in q for v in x]; e=[4]*r.randrange(3); yield 'sort_records',[('out','i32',f(a)+e)],True,[f(w)+e]
