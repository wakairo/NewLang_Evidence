"""#2480 土台の上のライブラリの模型（Track M）。Pankの試験ではない。
join: 対のリンクを書く唯一の関数。K「a.next=b <=> b.prev=a」を、どの引数でも戻すか。
point: 数えるリンクを書く唯一の関数。refs = 指すリンクの本数 を戻すか。ノード1〜nの全状態×全引数。"""
import itertools,random
def join(N,a,b):
    w=0
    if a is not None:
        o=N[a][0]
        if o is not None:N[o][1]=None;w+=1
        N[a][0]=b;w+=1
    if b is not None:
        o=N[b][1]
        if o is not None:N[o][0]=None;w+=1
        N[b][1]=a;w+=1
    return w
def K(N):
    return all((N[a][0]==b)==(N[b][1]==a) for a in N for b in N) and all(l is None or l in N for x in N.values() for l in x)
def states(n):   # Kを満たす状態 = 部分単射 next
    def go(i,used,nx):
        if i==n:yield list(nx);return
        for t in [None]+[t for t in range(n) if t not in used]:
            yield from go(i+1,used|({t} if t is not None else set()),nx+[t])
    for nx in go(0,frozenset(),[]):
        N={i:[nx[i],None] for i in range(n)}
        for i in range(n):
            if nx[i] is not None:N[nx[i]][1]=i
        yield N
cnt=bad=rem=0
for n in range(1,6):
    for N0 in states(n):
        assert K(N0)
        for a,b in itertools.product([None]+list(range(n)),repeat=2):
            N={i:list(x) for i,x in N0.items()};join(N,a,b);cnt+=1
            bad+=not(K(N) and (a is None or N[a][0]==b) and (b is None or N[b][1]==a))
        for x in range(n):          # 自分のリンクが両方Noneなら、指すリンクは無い
            if N0[x]==[None,None]:rem+=1;bad+=any(x in l for l in N0.values())
print('join: 状態x引数',cnt,'解放の条件',rem,'破れ',bad)
# 完成形: 挿入・切離しを join だけで書く。書込みの本数も数える
def lst(N):
    r=[];c=N[0][0]
    while c is not None:r.append(c);c=N[c][0]
    return r
mx=[0,0];ref=0
for s in range(500):
    R=random.Random(s);N={0:[None,None]};i=1;want=[]
    for _ in range(300):
        if R.random()<.55 or not want:
            k=R.randrange(len(want)+1);p=([0]+want)[k];nx=N[p][0];N[i]=[None,None]
            w=join(N,i,nx)+join(N,p,i);mx[0]=max(mx[0],w);want.insert(k,i);i+=1
        else:
            x=R.choice(want);assert N[x]!=[None,None];ref+=1   # 切り離す前は断られる
            nx,p=N[x];mx[1]=max(mx[1],join(N,p,nx));assert N[x]==[None,None];del N[x];want.remove(x)
        assert lst(N)==want and K(N)
print('完成形 500通り一致。書込み 挿入/切離し 最大',mx,'切り離す前の解放を断る',ref)
# point
def point(N,C,a,f,v):
    if v is not None:C[v]+=1
    o=N[a][f];N[a][f]=v
    if o is not None:C[o]-=1
c=b=0
for n in range(1,4):
    for f in itertools.product([None]+list(range(n)),repeat=2*n):
        N0={i:[f[2*i],f[2*i+1]] for i in range(n)};inb=lambda N,x:sum(l==x for q in N.values() for l in q)
        C0={i:inb(N0,i) for i in range(n)}
        for a,g,v in itertools.product(range(n),(0,1),[None]+list(range(n))):
            N={i:list(x) for i,x in N0.items()};C=dict(C0);point(N,C,a,g,v);c+=1;b+=any(C[i]!=inb(N,i) for i in N)
print('point: 状態x引数',c,'破れ',b)
