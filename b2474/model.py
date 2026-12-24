"""World counts and precision of two designs on the generator's own program model (fuzz56).
split : keep one world per path; optionally fuse worlds whose live state is equal.
weak  : one world; at a join every link/field becomes the union of its candidates."""
import sys,csv,collections,json
from multiprocessing import Pool
import fuzz56 as F
def uses(b,acc):
    for s in b:
        k=s[0]
        if k=='link' and s[3] and s[3][0]=='l': acc.add(s[3][1])
        elif k in('fol','rdp'): acc.add(s[2])
        elif k=='getp': acc.add(s[2])
        elif k=='sell':
            for t in s[3:5]:
                if t and t[0]=='l': acc.add(t[1])
        elif k=='if': uses(s[2],acc); uses(s[3],acc)
        elif k=='alloc': uses(s[2],acc)
    return acc
class Bad(Exception): pass
# state: (names, dom-alive frozenset of ids, mem, env)  ids are fresh per birth; canonicalised when compared
def split(prog,dom,fuse,cap=5000):
    peak=[1]; steps=[0]
    def canon(st,live):
        name,mem,env=st
        ren={i:('N',x) for x,i in name.items() if i in mem}
        f=lambda i: None if i is None else ren.get(i,'dead')
        return (tuple(sorted((x,f(i)) for x,i in name.items())),
                tuple(sorted((ren[i],f(m['next']),f(m['prev'])) for i,m in mem.items())),
                tuple(sorted((v,f(i)) for v,i in env.items() if v in live)))
    def norm(ws,live):
        if fuse:
            d={}
            for w in ws: d.setdefault(canon(w,live),w)
            ws=list(d.values())
        peak[0]=max(peak[0],len(ws)); steps[0]+=len(ws)
        if len(ws)>cap: raise OverflowError
        return ws
    ctr=[0]
    def born(w,x): ctr[0]+=1; name,mem,env=w; return ({**name,x:ctr[0]},{**mem,ctr[0]:{'next':None,'prev':None}},env)
    def val(w,t): return None if t is None else w[0][t[1]] if t[0]=='n' else w[2][t[1]]
    def deref(w,i):
        if i not in w[1]: raise Bad('stale')
        x=[x for x,j in w[0].items() if j==i][0]
        if dom[x]!='life': raise Bad('domain')
    def go(b,ws,after):
        for n,s in enumerate(b):
            k=s[0]; out=[]; live=uses(b[n+1:],set())|after
            if k=='if':
                out=go(s[2],ws,live)+go(s[3],ws,live)
            elif k=='alloc':
                outer=[dict(w[0]) for w in ws]
                ins=go(s[2],[born(w,s[1]) for w in ws],live)
                out=ws+[({x:i for x,i in w[0].items() if x!=s[1]},w[1],w[2]) for w in ins]
            else:
                for w in ws:
                    name,mem,env=w; st=lambda v,i:(name,mem,{**env,v:i})
                    if k=='link': i=name[s[1]]; out.append((name,{**mem,i:{**mem[i],s[2]:val(w,s[3])}},env))
                    elif k=='get': out.append(st(s[1],mem[name[s[2]]][s[3]]))
                    elif k=='fol':
                        if env[s[2]] is not None: deref(w,env[s[2]])
                        out.append(w)
                    elif k=='selp': out+= [st(s[1],name[s[3]]),st(s[1],name[s[4]])]
                    elif k=='sell': out+= [st(s[1],val(w,s[3])),st(s[1],val(w,s[4]))]
                    elif k=='rdp': deref(w,env[s[2]]); out.append(w)
                    elif k=='getp': deref(w,env[s[2]]); out.append(st(s[1],mem[env[s[2]]]['next']))
                    elif k=='free': out.append((name,{i:m for i,m in mem.items() if i!=name[s[1]]},env))
            ws=norm(out,live)
        return ws
    w=({},{},{})
    for i in range(3): w=born(w,i)
    try: go(prog,[w],set()); r='ok'
    except Bad as e: r=str(e)
    except OverflowError: r='cap'
    return r,peak[0],steps[0]
def weak(prog,dom):
    S=frozenset; ctr=[0]
    def born(w,x): ctr[0]+=1; return ({**w[0],x:ctr[0]},{**w[1],ctr[0]:{'next':S([None]),'prev':S([None])}},w[2],{**w[3],ctr[0]:x})
    def deref(w,c):
        for i in c:
            if i is None: continue
            if i not in w[1]: raise Bad('stale')
            if dom[w[3][i]]!='life': raise Bad('domain')
    def val(w,t): return S([None]) if t is None else S([w[0][t[1]]]) if t[0]=='n' else w[2][t[1]]
    def join(a,b):
        mem={i:{f:a[1][i][f]|b[1][i][f] for f in('next','prev')} for i in a[1] if i in b[1]}
        env={v:a[2][v]|b[2][v] for v in a[2] if v in b[2]}
        return (a[0],mem,env,{**a[3],**b[3]})
    def go(b,w):
        for s in b:
            k=s[0]; name,mem,env,orig=w; st=lambda v,c:(name,mem,{**env,v:c},orig)
            if k=='link': i=name[s[1]]; w=(name,{**mem,i:{**mem[i],s[2]:val(w,s[3])}},env,orig)
            elif k=='get': w=st(s[1],mem[name[s[2]]][s[3]])
            elif k=='fol': deref(w,env[s[2]])
            elif k=='selp': w=st(s[1],S([name[s[3]],name[s[4]]]))
            elif k=='sell': w=st(s[1],val(w,s[3])|val(w,s[4]))
            elif k=='rdp': deref(w,env[s[2]])
            elif k=='getp': deref(w,env[s[2]]); w=st(s[1],S().union(*[mem[i]['next'] for i in env[s[2]]]))
            elif k=='if': w=join(go(s[2],w),go(s[3],w))
            elif k=='alloc':
                q=go(s[2],born(w,s[1])); w=join(w,(name,q[1],q[2],q[3]))
            elif k=='free': w=(name,{i:m for i,m in mem.items() if i!=name[s[1]]},env,orig)
        return w
    w=({},{},{},{})
    for i in range(3): w=born(w,i)
    try: go(prog,w); return 'ok'
    except Bad as e: return str(e)
def one(seed):
    prog,dom=F.make(seed); k=F.oracle(prog,dom)
    if k is None: return seed,'cap',None,None,None
    return seed,'safe' if not k else '+'.join(sorted(k)),split(prog,dom,False),split(prog,dom,True),weak(prog,dom)
if __name__=='__main__':
    with Pool(4) as p: R=p.map(one,range(70000,74000),chunksize=20)
    json.dump(R,open('model.json','w'))
    C=collections.Counter
    print(C(r[1] if r[1] in('safe','cap') else 'bad' for r in R))
    R=[r for r in R if r[1]!='cap']
    print('split verdict vs oracle',C((('safe' if r[1]=='safe' else 'bad'),r[2][0]=='ok',r[3][0]=='ok') for r in R))
    print('weak verdict vs oracle',C((('safe' if r[1]=='safe' else 'bad'),r[4]=='ok') for r in R))
    S=[r for r in R if r[1]=='safe']
    q=lambda v:[sorted(v)[int(len(v)*x)] for x in(.5,.75,.9,.95,.99)]+[max(v)]
    print('peak worlds, no fuse  p50/75/90/95/99/max',q([r[2][1] for r in S]))
    print('peak worlds, fused                      ',q([r[3][1] for r in S]))
    print('statement*world steps no fuse',q([r[2][2] for r in S]),'fused',q([r[3][2] for r in S]))
    for lim in(4,8,16,32,64): print('fits',lim,'no fuse',sum(r[2][1]<=lim for r in S),'fused',sum(r[3][1]<=lim for r in S),'/',len(S))
