def go(a,at,o):
    if at>=len(a): o+=a+[10]; return
    for i in range(at,len(a)):
        a[at],a[i]=a[i],a[at]; go(a,at+1,o); a[at],a[i]=a[i],a[at]
def cases(r):
    for n in (0,1,2,3,4,4,5):
        a=[r.randrange(97,123) for _ in range(n)]; o=[]; go(list(a),0,o)
        yield 'permutations',[('out','u8',a),('out','u8',[0]*(len(o)+3))],len(o),[a,o+[0]*3]
        yield 'permutations',[('out','u8',a),('out','u8',[0]*(len(o)-1))],-1,[a,o[:-1]]
