import random
# #2480 変形「接続の表」: スロットと接続を同じ集合に置き、peerで互いを指す。Pythonの模型で、Pankの試験ではない
def run(seed):
    R=random.Random(seed); N={}; nid=0; mx=[0,0]; cnt=0
    def add(key):
        nonlocal nid
        N[nid]=dict(next=None,prev=None,peer=None,key=key,c=0); nid+=1; return nid-1
    def setl(a,f,v):
        nonlocal cnt
        o=N[a][f]
        if v is not None: N[v]['c']+=1; cnt+=1
        N[a][f]=v
        if o is not None: N[o]['c']-=1; cnt+=1
    def rel(x):
        if N[x]['c']: return False
        for f in('next','prev','peer'): setl(x,f,None)
        del N[x]; return True
    def attach(slot,key):
        if N[slot]['peer'] is not None: return False
        e=add(key); a=N[0]['next']
        setl(e,'prev',0); setl(e,'next',a); setl(0,'next',e)
        if a is not None: setl(a,'prev',e)
        setl(slot,'peer',e); setl(e,'peer',slot); return True
    def detach(e,forget=False):
        n,p,q=N[e]['next'],N[e]['prev'],N[e]['peer']
        setl(e,'next',None); setl(e,'prev',None); setl(e,'peer',None)
        if p is not None: setl(p,'next',n)
        if n is not None: setl(n,'prev',p)
        if q is not None and not forget: setl(q,'peer',None)
    def check(want,table):
        for a in N:
            assert N[a]['c']==sum(N[b][f]==a for b in N for f in('next','prev','peer'))
            assert all(N[a][f] is None or N[a][f] in N for f in('next','prev','peer'))
        got=[];x=N[0]['next']
        while x is not None: got.append(N[x]['key']); x=N[x]['next']
        assert got==want
        s=N[0]['peer']; t={}
        while s is not None: t[N[s]['key']]=None if N[s]['peer'] is None else N[N[s]['peer']]['key']; s=N[s]['next']
        assert t==table
    add(0); want=[]; table={}
    for step in range(1,200):
        k=R.random()
        slots=[];s=N[0]['peer']
        while s is not None: slots.append(s); s=N[s]['next']
        if k<.1 or not slots:
            s=add(1000+step); setl(s,'next',N[0]['peer']); setl(0,'peer',s); table[1000+step]=None
        elif k<.55:
            s=R.choice(slots); b=cnt
            if attach(s,step): want.insert(0,step); table[N[s]['key']]=step; mx[0]=max(mx[0],cnt-b)
        else: # 表から、またはリストの先頭から外す
            x=N[R.choice(slots)]['peer'] if k<.8 else N[0]['next']
            if x is not None:
                key=N[x]['key']; b=cnt; detach(x); mx[1]=max(mx[1],cnt-b); assert rel(x)
                want.remove(key); table={a:(None if v==key else v) for a,v in table.items()}
        check(want,table)
    if N[0]['next'] is not None: # 壊れた変種: 表を消し忘れる
        x=N[0]['next']; q=N[x]['peer']; detach(x,True); assert not rel(x); setl(q,'peer',None); assert rel(x)
    while N[0]['next'] is not None: x=N[0]['next']; detach(x); assert rel(x)
    while N[0]['peer'] is not None:
        s=N[0]['peer']; n=N[s]['next']; setl(0,'peer',n); setl(s,'next',None); assert rel(s)
    assert rel(0) and not N
    return mx
r=[run(s) for s in range(500)]
print('ok 500; count updates attach/detach max', max(a for a,_ in r), max(b for _,b in r))
