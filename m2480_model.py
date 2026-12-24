import random
# C1: 任意のリンク書込みと解放。C2: 任意のconnect/cutと解放。毎回、約束を総当たりで確認
def c1(seed):
    R=random.Random(seed); N={}; i=0; rel=ref=0
    def setl(a,f,v):
        o=N[a][f]
        if v is not None:N[v]['c']+=1
        N[a][f]=v
        if o is not None:N[o]['c']-=1
    for _ in range(300):
        k=R.random()
        if k<.25 or not N: N[i]={'n':None,'p':None,'c':0}; i+=1
        elif k<.7: setl(R.choice(list(N)),R.choice('np'),R.choice(list(N)+[None]*3))
        else:
            x=R.choice(list(N))
            if N[x]['c']==0:
                for f in'np':setl(x,f,None)
                del N[x]; rel+=1
            else: ref+=1
        for a in N:
            assert all(N[a][f] is None or N[a][f] in N for f in'np')
            assert N[a]['c']==sum(N[b][f]==a for b in N for f in'np')
    return rel,ref
def c2(seed):
    R=random.Random(seed); N={}; i=0; rel=ref=0
    O={'n':'p','p':'n'}
    def cut(a,f):
        b=N[a][f]
        if b is not None: N[b][O[f]]=None; N[a][f]=None
    for _ in range(300):
        k=R.random()
        if k<.25 or not N: N[i]={'n':None,'p':None}; i+=1
        elif k<.55:
            a,b=R.choice(list(N)),R.choice(list(N)); cut(a,'n');cut(b,'p');N[a]['n']=b;N[b]['p']=a
        elif k<.7: cut(R.choice(list(N)),R.choice('np'))
        else:
            x=R.choice(list(N))
            if N[x]=={'n':None,'p':None}: del N[x]; rel+=1
            else: ref+=1
        for a in N:
            for f in'np':
                b=N[a][f]; assert b is None or (b in N and N[b][O[f]]==a)
    return rel,ref
# 完成形の挿入/切離し/drain
def full(seed,cand):
    R=random.Random(seed);N={0:{'n':None,'p':None,'c':0}};i=1;ops=[0];want=[];mx=0
    def setl(a,f,v):
        o=N[a][f]
        if v is not None:N[v]['c']+=1;ops[0]+=1
        N[a][f]=v
        if o is not None:N[o]['c']-=1;ops[0]+=1
    def cut(a,f):
        b=N[a][f]
        if b is not None:N[b]['p' if f=='n' else 'n']=None;N[a][f]=None
    def con(a,b):cut(a,'n');cut(b,'p');N[a]['n']=b;N[b]['p']=a
    def unlink(e):
        n,p=N[e]['n'],N[e]['p']
        if cand==1:
            setl(e,'n',None);setl(e,'p',None)
            if p is not None:setl(p,'n',n)
            if n is not None:setl(n,'p',p)
        elif p is not None and n is not None:con(p,n)
        else:cut(e,'n');cut(e,'p')
    def rel(e):
        assert (N[e]['c']==0 if cand==1 else True) and N[e]['n'] is None and N[e]['p'] is None
        del N[e]
    for _ in range(200):
        if R.random()<.55 or not want:
            e=i;i+=1;N[e]={'n':None,'p':None,'c':0};a=N[0]['n'];b0=ops[0]
            if cand==1:
                setl(e,'p',0);setl(e,'n',a);setl(0,'n',e)
                if a is not None:setl(a,'p',e)
            else:
                con(0,e)
                if a is not None:con(e,a)
            mx=max(mx,ops[0]-b0);want.insert(0,e)
        else:
            e=R.choice(want);b0=ops[0];unlink(e);mx=max(mx,ops[0]-b0);rel(e);want.remove(e)
        got=[];c=N[0]['n']
        while c is not None:got.append(c);c=N[c]['n']
        assert got==want
    while N[0]['n'] is not None:x=N[0]['n'];unlink(x);rel(x)
    rel(0);assert not N
    return mx
for f in(c1,c2):
    r=[f(s) for s in range(500)];print(f.__name__,sum(a for a,_ in r),sum(b for _,b in r))
for c in(1,2):print('full',c,max(full(s,c) for s in range(500)))
