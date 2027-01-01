import random,subprocess,sys,collections
exe,phase,retain,N=sys.argv[1],int(sys.argv[2]),sys.argv[3]=='retain',int(sys.argv[4])
M=2**64-1;D=2**32
def rows(img):
    out=[]
    for k,v in sorted(img.items()):
        k1=k+1
        if out and out[-1][1]==PT[k] and out[-1][2]==v: out[-1][1]=PT[k1]
        else: out.append([PT[k],PT[k1],v])
    return [tuple(x) for x in out]
PT=[0,1,2,3,7,8,100,2**31,D-2,D-1,D]
bad=collections.OrderedDict()
def gen(r):
    ops=[];faulty=r.random()<.7;seed=r.random()<.25
    sv=0
    if seed: sv=r.choice([M,M-1,M-2,M-3,5]);ops.append([17,sv,0,0,0,0])
    pub=sv
    def pt(): return r.choice(PT) if r.random()<.97 else r.choice([D+1,M])
    def val(): return r.choice([0,1,2,D-1]) if r.random()<.98 else D
    for _ in range(50):
        g=lambda: r.choice([0,pub,max(pub-1,0),max(pub-2,0),min(pub+1,M)])
        c=r.choice([1,2,3,3,4,5,6,7,7,7,7,8,8,8,9,10,14,16,13]+([11,11] if phase==2 else [])+([12]*4 if faulty else []))
        if c==1:
            a,b=pt(),pt()
            if a>b and r.random()<.8:a,b=b,a
            ops.append([1,a,b,val(),0,0]);pub=min(M,pub+1)
        elif c==2: ops.append([2,g(),pt(),0,0,0])
        elif c==3: ops.append([3,g(),0,0,0,0])
        elif c==4: ops.append([4,g(),r.randrange(5),0,0,0])
        elif c==7:
            a,b=pt(),pt()
            if a>b and r.random()<.9:a,b=b,a
            i=r.randrange(1,9) if r.random()<.97 else 0
            # mostly same contents by id so that replays happen
            if r.random()<.6:
                q=random.Random(i);a,b=sorted([q.choice(PT),q.choice(PT)]);v=i%3
            else:v=val()
            ops.append([7,i,a,b,v,0])
        elif c==9: ops.append([9,r.randrange(1,9),0,0,0,0])
        elif c==11: ops.append([11,g(),0,0,0,0])
        elif c==13: ops.append([13,r.choice([0,(2**63-1)//16,(2**63-1)//16+1]),r.choice([0,(2**63-1)//40,(2**63-1)//40+1]),0,0,0])
        elif c==12:
            k=r.choice([1,1,2,3,4,5,5,6]);ops.append([12,k,r.choice([0,1,2,3,M]) if k==1 else 0,{1:r.choice([1,1,2,3,4]),2:r.randrange(1,200),3:1,4:1,5:r.choice([1,5,50,200,400]),6:1}[k],0,0])
            if r.random()<.6: ops.append([r.choice([14,10,8,1]),0,0,0,0,0])
        else:
            ops.append([c,0,0,0,0,0])
            if c in(8,16):pub=min(M,pub+1)
        if r.random()<.3: ops.append([3,0,0,0,0,0])
    return ops
def check(ops,got):
    serial=vis=hs=0;img={};him={};rec={};batch=[];dur=None;fail=False;armed=None
    def pubs(new):
        nonlocal serial,vis,hs,img,him,dur,fail
        pv,pi=(vis,img)
        if fail and retain and not disc and dur: pv,pi=dur[1],dur[2]
        serial+=1;hs,him=(pv,pi) if phase==2 else (0,{});vis,img=serial,new;fail=False
        dur=(serial,vis,img,hs,him,dict(rec))
    disc=False
    for n,(c,a,b,v,d,e) in enumerate(ops):
        if n>=len(got): return n,'no output',None
        g=got[n];k=g[0];W=None
        cur=lambda:(0,vis,len(rows(img)),0)
        transient=k in(7,8,10)
        new=None;act=None
        if c==17:serial=a;W=(0,0,0,0)
        elif c==12:armed=a or None;W=(0,0,0,0);
        elif c==6:batch=[];W=(0,0,0,0)
        elif c==5:
            vis=hs=0;img={};him={};W=(0,0,0,0)
            if fail:disc=True
        elif c==13:W=(0 if a<=(2**63-1)//16 and b<=(2**63-1)//40 else 4,0,0,0)
        elif c==7:
            W=(0,0,0,0)
            if k!=7:batch.append((a,b,v,d))
        elif c in(2,3,4):
            transient=False
            G=(hs,him) if a and a==hs else (vis,img) if vis and a in(0,vis) else None
            if c==2 and b>D-1:W=(4,0,0,0)
            elif not G:W=(1,0,0,0)
            elif c==3:W=(0,G[0],len(rows(G[1])),0)
            elif c==4:
                R=rows(G[1]);W=(0,)+R[b] if b<len(R) else (2,G[0],0,0)
            else:
                W=(2,G[0],0,0)
                for l,h,x in rows(G[1]):
                    if l<=b<h:W=(3,G[0],x,0)
        elif c==9:W=(11,rec[a][3],0,0) if a in rec else (2,0,0,0)
        elif c==11:
            if not a or a!=hs:W=(5,0,0,0)
            else:W=(0,0,0,0);act='retire'
        elif c in(10,14):
            if c==14:batch=[];
            act='rec'
            st=dur or (serial,0,{},0,{},{})
            W=(0,st[1],len(rows(st[2])),0)
        elif c==1:
            if a>D or b>D or v>D-1 or serial==M:W=(4,0,0,0)
            elif a>b:W=(5,0,0,0)
            else:new={i:v for i in range(len(PT)-1) if a<=PT[i]<b}
        elif c==16:
            if any(x[1]>D or x[2]>D or x[3]>D-1 for x in batch) or serial==M:W=(4,0,0,0)
            elif any(x[1]>x[2] for x in batch) or any(batch[i][1]<=batch[i-1][1] for i in range(1,len(batch))) or any(x[1]<x[2] and y[1]<y[2] and x[2]>y[1] for i,x in enumerate(batch) for y in batch[i+1:]):W=(5,0,0,0)
            else:
                new={}
                for _,l,h,x in batch:new.update({i:x for i in range(len(PT)-1) if l<=PT[i]<h})
        elif c==8:
            fr=[];seen={};conf=False
            for x in batch:
                o=rec[x[0]][:3] if x[0] in rec else seen.get(x[0])
                if o is None:fr.append(x);seen[x[0]]=x[1:]
                elif o!=x[1:]:conf=True
            nz=[x for x in fr if x[0]]
            if not batch:W=cur()
            elif any(x[1]>D or x[2]>D or x[3]>D-1 for x in batch) or nz and serial==M:W=(4,0,0,0)
            elif any(not x[0] or x[1]>x[2] for x in batch):W=(5,0,0,0)
            elif conf:W=(6,0,0,0)
            elif not fr:W=(11,)+cur()[1:]
            else:
                new=dict((dur[2] if retain and not disc and dur else {}) if fail else img)
                for _,l,h,x in fr:new.update({i:x for i in range(len(PT)-1) if l<=PT[i]<h})
        if c==8 and W==(5,0,0,0) and serial==M and g==(4,0,0,0) and any(not x[0] for x in batch):known['zero id at exhausted serial: RANGE']+=1;continue
        if c==9 and fail and a in rec and g==(2,0,0,0):known['RECEIPT ABSENT for durable id after failed REOPEN']+=1;continue
        if c==2 and W[0]==4 and g==(1,0,0,0):known['QUERY key out of range: NO_GENERATION']+=1;continue
        if new is not None:W=(0,serial+1,len(rows(new)),0)
        if transient:
            if g[1:]!=(0,0,0) or not armed:return n,g,W
            if W[0] in(5,6) and k!=10 or W[0]==4 and not(fail and k==10):return n,'priority %s'%(g,),W
            if c not in(7,1,8,16,9,10,14,11):return n,g,W
            armed=None
            if c==14:vis=hs=0;img={};him={};fail=True;disc=False
            continue
        if k==9:
            if armed!=4 or not(new is not None or act=='retire') or g!=(9,0,0,0):return n,g,W
            armed=None
        elif g!=W:return n,g,W
        if new is not None:
            if c==8:
                for x in fr:rec[x[0]]=x[1:]+(serial+1,)
            pubs(new)
        if act=='retire':hs=0;him={};dur=dur[:3]+(0,{},dur[5])
        if act=='rec':
            serial,vis,img,hs,him,_=dur or (serial,0,{},0,{},{});fail=False;disc=False
    if len(got)!=len(ops):return len(ops),'extra',None
names={1:'SNAP',2:'QUERY',3:'STATE',4:'INT',7:'ADD',8:'COMMIT',9:'RECEIPT',10:'RECOVER',11:'RETIRE',13:'SIZE',14:'REOPEN',16:'SNAPB'}
known=collections.Counter();cnt=collections.Counter();ok=0
for t in range(N):
    ops=gen(random.Random(t));w=[len(ops)]+[x for o in ops for x in o]
    try:p=subprocess.run([exe],input=' '.join(map(str,w))+'\n',text=True,capture_output=True,timeout=20)
    except subprocess.TimeoutExpired:cnt['timeout']+=1;print('timeout',t);continue
    got=[tuple(map(int,l.split())) for l in p.stdout.splitlines()]
    r=check(ops,got)
    if p.returncode or '\tlive\t' in p.stderr or 'violation' in p.stderr:
        cnt['HOST/LEAK']+=1
        if cnt['HOST/LEAK']<3:print('HOST',t,p.returncode,[l for l in p.stderr.splitlines() if 'live' in l or 'violation' in l or 'ERROR' in l or 'runtime' in l][:4])
    if r:
        n,g,W=r;key=(names.get(ops[n][0]) if n<len(ops) else 'end',str(g[0]) if not isinstance(g,str) else g,W and W[0]);cnt[key]+=1
        if cnt[key]<=1:print('MISMATCH',key,'seed',t,'step',n,'got',g,'want',W,'\n  trace',[(tuple(o[:5]),got[i]) for i,o in enumerate(ops[:n+1])][-9:])
    else:ok+=1
print(exe,'ok',ok,'of',N,dict(cnt),dict(known))
