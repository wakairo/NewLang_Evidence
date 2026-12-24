"""#2480 attach/detach の模型（Track M）。Pankの試験ではない。Kを満たす全状態（ノード1〜5）×全引数。
detach(e): 自分の両隣をつなぎ、自分を空に。attach(p,e): eが空の時だけpの次に入れる。"""
import itertools
def K(N): return all((N[a][0]==b)==(N[b][1]==a) for a in N for b in N)
def detach(N,e):
    n,p=N[e];N[e]=[None,None]
    if p is not None:N[p][0]=n
    if n is not None:N[n][1]=p
def attach(N,p,e,guard=False):
    if N[e]!=[None,None]:return False
    if guard and p==e:return False
    n=N[p][0];N[e]=[n,p];N[p][0]=e
    if n is not None:N[n][1]=e
    return True
def states(n):
    def go(i,u,nx):
        if i==n:yield list(nx);return
        for t in [None]+[t for t in range(n) if t not in u]:yield from go(i+1,u|({t} if t is not None else set()),nx+[t])
    for nx in go(0,frozenset(),[]):
        N={i:[nx[i],None] for i in range(n)}
        for i in range(n):
            if nx[i] is not None:N[nx[i]][1]=i
        yield N
c=b=u=0
for n in range(1,6):
    for S in states(n):
        for e in range(n):
            N={i:list(x) for i,x in S.items()};detach(N,e);c+=1
            b+=not K(N) or (N[e]==[None,None] and any(e in l for l in N.values()));own=S[e]==[e,e];b+=(N[e]!=[None,None])!=own
            for p in range(n):
                N={i:list(x) for i,x in S.items()};attach(N,p,e);c+=1;b+=not K(N)
                N={i:list(x) for i,x in S.items()};attach(N,p,e,True);u+=not K(N)
print('通り',c,'破れ',b,'/ p!=e を断る版でも',u)
