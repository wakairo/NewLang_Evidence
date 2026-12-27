def base(r):
    d=list(range(1,10)); r.shuffle(d); R=[g*3+i for g in r.sample(range(3),3) for i in r.sample(range(3),3)]; C=[g*3+i for g in r.sample(range(3),3) for i in r.sample(range(3),3)]
    return [d[(3*(y%3)+y//3+x)%9] for y in R for x in C]
def ok(b,i,v):
    y,x=divmod(i,9); t,l=y//3*3,x//3*3
    return all(b[y*9+k]!=v and b[k*9+x]!=v and b[(t+k//3)*9+l+k%3]!=v for k in range(9))
def solve(b):
    if 0 not in b: return True
    i=b.index(0)
    for v in range(1,10):
        if ok(b,i,v):
            b[i]=v
            if solve(b): return True
            b[i]=0
    return False
def cases(r):
    for k in range(8):
        b=base(r)
        for i in r.sample(range(81),r.choice([5,20,34])): b[i]=0
        w=list(b); g=solve(w); yield 'sudoku',[('out','u8',b)],g,[w]
    b=base(r); b[0]=b[80]=0; b[1]=b[2]; w=list(b); g=solve(w); yield 'sudoku',[('out','u8',b)],g,[w]
    yield 'sudoku',[('out','u8',[0]*5)],False,[[0]*5]
