def cases(r):
    for n,w in enumerate([1,1,0,0,2,10,4,40]): yield 'queens',[n],w,[]
    yield 'queens',[17],0,[]
