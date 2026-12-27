def code(t):
    n=[[t.count(i),0,0,False] for i in range(256)]
    def low():
        b=None
        for i,x in enumerate(n):
            if not x[3] and x[0] and (b is None or x[0]<n[b][0]): b=i
        return b
    while True:
        a=low(); n[a][3]=True; b=low()
        if b is None: break
        n[b][3]=True; n.append([n[a][0]+n[b][0],a,b,False])
    c={}
    def go(i,s):
        if i<256: c[i]=s or '0'
        else: go(n[i][1],s+'0'); go(n[i][2],s+'1')
    go(a,''); return c
def cases(r):
    yield 'huffman',[('in','u8',[]),('out','u8',[1])],0,[[1]]
    for k in range(14):
        m=r.choice([1,2,4,9]); t=[r.choice([97,98,99,100,255,0][:r.choice([1,3,6])]) for _ in range(m*3)]; c=code(t); w=[ord(x) for b in t for x in c[b]]
        yield 'huffman',[('in','u8',t),('out','u8',[7]*(len(w)+2))],len(w),[w+[7,7]]
        yield 'huffman',[('in','u8',t),('out','u8',[7]*(len(w)-1))],-1,[None]
