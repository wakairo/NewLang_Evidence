"""Random loop bodies over the same state kept in different places.
usage: loopfuzz.py BIN START N DIR [native_every]
Every body is rendered once per storage mode. An independent evaluator gives the
expected values. Reported: UNSOUND (accepted, but some input traps), VALUE
(native result differs), C17 (CHECK passes, no C or C does not compile),
INTERNAL, and MODE (one mode accepted, another not)."""
import random,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
MODES=['outer','struct','carry','carrystruct','param','paramstruct','refs','fieldrefs']
CAR=('carry','carrystruct','param','paramstruct')
class Trap(Exception): pass
class Brk(Exception): pass
class Cont(Exception): pass
class Ret(Exception): pass
V=['v0','v1','v2']
def gexpr(r,vs):
    k=r.randrange(10)
    if k<3: return ('c',r.choice([0,1,2,7,200,255]))
    if k<5: return ('x',)
    if k<8: return ('v',r.choice(V))
    if k==8 and vs: return ('l',r.choice(vs))
    return ('v',r.choice(V))
def gcond(r,vs):
    k=r.randrange(4)
    if k==0: return ('ltx',r.choice([1,5,128]))
    if k==1: return ('lti',r.choice([1,2]))
    if k==2: return ('eq',r.choice(V),r.choice([0,1,7]))
    return ('lt',r.choice(V),r.choice([1,8,255]))
def gstmt(r,d,vs,sums,arr):
    k=r.randrange(18)
    if k<5: return ('set',r.choice(V),gexpr(r,vs))
    if k==5: return ('inc',r.choice(V),r.choice(V))          # guarded v = w+1 or 0
    if k==6: return ('div',r.choice(V),r.choice([9,200]),r.choice(V),r.random()<.7)
    if k==7 and sums: return ('sets',r.choice(['A','B','C']),gexpr(r,vs),gexpr(r,vs))
    if k==8 and sums: return ('match',gblock(r,d-1,vs,sums,arr,2),gblock(r,d-1,vs+['w'],sums,arr,2),gblock(r,d-1,vs+['w'],sums,arr,2))
    if k==9 and arr: return ('aset',r.choice(['xs','ys']),r.choice(['i',0,1,2]),gexpr(r,vs))
    if k==10 and arr: return ('aget',r.choice(V),r.choice(['xs','ys']),r.choice(['i',0,2]))
    if k==11 and d>0: return ('exit',gcond(r,vs),r.choice(['break','continue','return']))
    if k==17 and sums: return ('pay',r.choice('BC'),gexpr(r,vs))
    if d>0: return ('if',gcond(r,vs),gblock(r,d-1,vs,sums,arr,2),gblock(r,d-1,vs,sums,arr,2))
    return ('set',r.choice(V),gexpr(r,vs))
def gblock(r,d,vs,sums,arr,n):
    return [gstmt(r,max(d,0),vs,sums,arr) for _ in range(r.randrange(0,n+1))]
# evaluator
def run(p,x,k):
    st=dict(zip(V,p['init'])); st={a:(x if b=='x' else b) for a,b in st.items()}
    st['s']=p['s0']; st['s']=(p['s0'],) if p['s0']=='A' else (p['s0'],3,4)
    st['xs']=[1,2,3]; st['ys']=[4,5,6]
    def E(e,l):
        return {'c':lambda:e[1],'x':lambda:x,'v':lambda:st[e[1]],'l':lambda:l[e[1]]}[e[0]]()
    def C(c,i):
        if c[0]=='ltx': return x<c[1]
        if c[0]=='lti': return i<c[1]
        return st[c[1]]==c[2] if c[0]=='eq' else st[c[1]]<c[2]
    def B(b,l,i):
        for s in b:
            t=s[0]
            if t=='set': st[s[1]]=E(s[2],l)
            elif t=='inc': st[s[1]]=st[s[2]]+1 if st[s[2]]<255 else 0
            elif t=='div':
                w=st[s[3]]
                if w==0:
                    if not s[4]: raise Trap()
                else: st[s[1]]=s[2]//w
            elif t=='sets': st['s']=('A',) if s[1]=='A' else (s[1],E(s[2],l),E(s[3],l))
            elif t=='match':
                v=st['s']; B(s[1+'ABC'.index(v[0])],l if v[0]=='A' else {**l,'w':v[1]},i)
            elif t=='pay':
                e=E(s[2],l)
                if st['s'][0]==s[1]: st['s']=(s[1],e)+st['s'][2:]
            elif t=='aset':
                j=i if s[2]=='i' else s[2]
                if j<3: st[s[1]][j]=E(s[3],l)
            elif t=='aget':
                j=i if s[3]=='i' else s[3]
                if j<3: st[s[1]]=st[s[2]][j]
            elif t=='if': B(s[2] if C(s[1],i) else s[3],l,i)
            elif t=='exit':
                if C(s[1],i): raise {'break':Brk,'continue':Cont,'return':Ret}[s[2]]()
    i=0; ret=False
    try:
        while i<k:
            try: B(p['body'],{},i)
            except Cont: pass
            i+=1
    except Brk: pass
    except Ret: ret=True
    if not ret: B(p['after'],{},0)
    a=st['s']; w={'A':0}.get(a[0],a[1] if a[0]!='A' else 0)
    return [st[v] for v in V]+[w,st['xs'][0],st['xs'][1],st['xs'][2],st['ys'][0],st['ys'][1],st['ys'][2]]
OUT=['v0','v1','v2','w','x0','x1','x2','y0','y1','y2']
# rendering
class R:
    def __init__(s,mode,p): s.m=mode; s.p=p; s.n=0; s.inloop=False
    def rd(s,v):
        if v=='s': return 's'
        m=s.m
        if m=='outer': return v
        if m=='struct': return 'p@'+v
        if m in CAR: return s.cv(v) if s.inloop else 'r@'+v
        return f'read({v})'
    def wr(s,v,e):
        m=s.m
        if m in('refs','fieldrefs') and v!='s': return f'store({v}, {e});'
        if v=='s': tgt='s' if m not in CAR else (s.cv('s') if s.inloop else 'us')
        elif m=='outer': tgt=v
        elif m=='struct': tgt='p@'+v
        elif s.inloop: tgt=s.cv(v)
        else: tgt='u@'+v
        return f'loan_write({tgt}) {{ |q| store(q, {e}) }};'
    def cv(s,v):
        if v=='s': return 'cs' if s.m[0]=='c' else 'qs'
        return {'param':'q'+v[1],'paramstruct':'qt@'+v}.get(s.m,'c'+v)
    def rds(s): return 's' if s.m not in CAR else (s.cv('s') if s.inloop else 'us')
    def new(s): s.n+=1; return f't{s.n}'
    def E(s,e): return {'c':lambda:f'u8({e[1]})','x':lambda:'x','v':lambda:s.rd2(e[1]),'l':lambda:e[1]}[e[0]]()
    def rd2(s,v):
        if s.m in CAR and not s.inloop: return 'u@'+v
        return s.rd(v)
    def C(s,c):
        if c[0]=='ltx': return f'x < u8({c[1]})'
        if c[0]=='lti': return f'i < usize({c[1]})' if s.inloop else f'usize(0) < usize({c[1]})'
        return f"{s.rd2(c[1])} {'==' if c[0]=='eq' else '<'} u8({c[2]})"
    def CL(s,c,o):
        if s.m not in('refs','fieldrefs') or c[0] in('ltx','lti'): return s.C(c)
        n=s.new(); o.append(f'let {n} = {s.rd2(c[1])};')
        return f"{n} {'==' if c[0]=='eq' else '<'} u8({c[2]})"
    def B(s,b):
        o=[]
        for q in b:
            t=q[0]
            if t=='set': n=s.new(); o.append(f'let {n} = {s.E(q[2])}; {s.wr(q[1],n)}')
            elif t=='inc':
                n,m=s.new(),s.new(); o.append(f'let {n} = {s.rd2(q[2])}; let {m} = if ({n} < u8(255)) {{ {n} + u8(1) }} else {{ u8(0) }}; {s.wr(q[1],m)}')
            elif t=='div':
                n,m=s.new(),s.new(); o.append(f'let {n} = {s.rd2(q[3])};')
                if q[4]: o.append(f'if ({n} == u8(0)) {{ unit }} else {{ let {m} = u8({q[2]}) / {n}; {s.wr(q[1],m)} }};')
                else: o.append(f'let {m} = u8({q[2]}) / {n}; {s.wr(q[1],m)}')
            elif t=='sets':
                n,m=s.new(),s.new()
                if q[1]=='A': o.append(s.wr('s','S::A'))
                elif q[1]=='B': o.append(f'let {n} = {s.E(q[2])}; {s.wr("s",f"S::B({n})")}')
                else: o.append(f'let {n} = {s.E(q[2])}; let {m} = {s.E(q[3])}; {s.wr("s",f"S::C(P {{ a: {n}, b: {m} }})")}')
            elif t=='match':
                y=s.new(); 
                o.append(f'let {y} = {s.rds()}; match {y} {{ A => {{ {s.B(q[1])} unit }}, B(w) => {{ {s.B(q[2])} unit }}, C(z) => {{ let w = z@a; {s.B(q[3])} unit }}, }};')
            elif t=='pay':
                n=s.new(); w=f'store(w, {n}); unit' if q[1]=='B' else f'store(w, P {{ a: {n}, b: read(w@b) }}); unit'
                w2=f'let old = read(w); let ob = old@b; store(w, P {{ a: {n}, b: ob }}); unit'
                arm={'B':f'B(w) => {{ store(w, {n}); unit }}, C(w) => {{ unit }}','C':f'B(w) => {{ unit }}, C(w) => {{ {w2} }}'}[q[1]]
                o.append(f'let {n} = {s.E(q[2])}; loan_write({s.rds()}) {{ |m| match m {{ A => {{ unit }}, {arm}, }} }};')
            elif t=='aset':
                n=s.new(); j='i' if q[2]=='i' else f'usize({q[2]})'
                w=f'let {n} = {s.E(q[3])}; store(element({q[1]}_, {j}), {n});'
                o.append(f'if (i < usize(3)) {{ {w} }} else {{ unit }};' if q[2]=='i' else w)
            elif t=='aget':
                n=s.new(); j='i' if q[3]=='i' else f'usize({q[3]})'
                w=f'let {n} = read(element({q[2]}_, {j})); {s.wr(q[1],n)}'
                o.append(f'if (i < usize(3)) {{ {w} }} else {{ unit }};' if q[3]=='i' else w)
            elif t=='if': o.append(f'if ({s.CL(q[1],o)}) {{ {s.B(q[2])} unit }} else {{ {s.B(q[3])} unit }};')
            elif t=='exit':
                x={'break':s.brk(),'continue':s.cont(),'return':s.ret()}[q[2]]
                o.append(f'if ({s.CL(q[1],o)}) {{ {x} }} else {{ unit }};')
        return ' '.join(o)
    def cont(s):
        a,b,c,d=[s.cv(v) for v in(*V,'s')]
        if s.m in('carry','param'): return f'continue(i + usize(1), {a}, {b}, {c}, {d});'
        if s.m=='carrystruct': return 'continue(i + usize(1), T { v0: cv0, v1: cv1, v2: cv2 }, cs);'
        if s.m=='paramstruct': return 'continue(i + usize(1), qt, qs);'
        return 'continue(i + usize(1));'
    def brk(s):
        a,b,c,d=[s.cv(v) for v in(*V,'s')]
        if s.m in CAR: return (f'loan_write(us) {{ |q| store(q, {d}) }}; ' if s.p['sums'] else '')+(f'break qt;' if s.m=='paramstruct' else f'break T {{ v0: {a}, v1: {b}, v2: {c} }};')
        return 'break unit;'
    def ret(s):
        if s.m in('refs','fieldrefs'): return 'return unit;'
        if s.m=='outer': return 'return T { v0: v0, v1: v1, v2: v2 };'
        if s.m=='struct': return 'return p;'
        return 'return T { v0: %s, v1: %s, v2: %s };'%tuple(s.cv(v) for v in V)
def render(p,mode,inputs):
    r=R(mode,p); A=p['arr']; S=p['sums']
    init=['x' if a=='x' else f'u8({a})' for a in p['init']]
    s0={'A':'S::A','B':'S::B(u8(3))','C':'S::C(P { a: u8(3), b: u8(4) })'}[p['s0']]
    r.inloop=True
    head={'carry':'let cv0 = q0; let cv1 = q1; let cv2 = q2; let cs = qs;','carrystruct':'let cv0 = qt@v0; let cv1 = qt@v1; let cv2 = qt@v2; let cs = qs;'}.get(mode,'')
    par={'carry':f', q0 = {init[0]}, q1 = {init[1]}, q2 = {init[2]}, qs = us','carrystruct':f', qt = T {{ v0: {init[0]}, v1: {init[1]}, v2: {init[2]} }}, qs = us'}; par=par.get(mode.replace('param','carry'),'')
    if not S:
        head=head.replace(' let cs = qs;',''); par=par.replace(', qs = us','')
    body=r.B(p['body']); 
    loop=f'loop (i = usize(0){par}) {{ if (i < k) {{ {head} {body} {r.cont()} }} else {{ {head} {r.brk()} }} }}'
    if not S: loop=loop.replace(', cs)',')').replace(', qs)',')')
    r.inloop=False
    if mode in CAR: after=f'let u = {loop}; '+r.B(p['after'])
    else: after=loop+'; '+r.B(p['after'])
    o='struct P { a: u8, b: u8 }\nstruct T { v0: u8, v1: u8, v2: u8 }\n'
    if S: o+='sum S { A, B(u8), C(P) }\n'
    end={'outer':'T { v0: v0, v1: v1, v2: v2 }','struct':'p','carry':'u','carrystruct':'u','param':'u','paramstruct':'u'}.get(mode)
    st={'outer':f'let v0 = {init[0]}; let v1 = {init[1]}; let v2 = {init[2]};','struct':f'let p = T {{ v0: {init[0]}, v1: {init[1]}, v2: {init[2]} }};'}.get(mode,'')
    ap='xs: ref<write, Array<u8, 3>>, ys: ref<write, Array<u8, 3>>, ' if A else ''
    sp='let xs_ = array_span(xs); let ys_ = array_span(ys);' if A else ''
    if mode in('refs','fieldrefs'):
        o+=f'fn g({ap}v0: ref<write, u8>, v1: ref<write, u8>, v2: ref<write, u8>, x: u8, k: usize) -> unit {{ {sp} {after} unit }}\n'
        a='xs, ys, ' if A else ''
        if mode=='refs':
            o+=f'fn f({ap}x: u8, k: usize) -> T {{ let v0 = {init[0]}; let v1 = {init[1]}; let v2 = {init[2]}; loan_write(v0) {{ |a0| loan_write(v1) {{ |a1| loan_write(v2) {{ |a2| g({a}a0, a1, a2, x, k) }} }} }}; T {{ v0: v0, v1: v1, v2: v2 }} }}\n'
        else:
            o+=f'fn f({ap}x: u8, k: usize) -> T {{ let p = T {{ v0: {init[0]}, v1: {init[1]}, v2: {init[2]} }}; loan_write(p@v0) {{ |a0| loan_write(p@v1) {{ |a1| loan_write(p@v2) {{ |a2| g({a}a0, a1, a2, x, k) }} }} }}; p }}\n'
    else:
        ds='' if not S else (f'let s = {s0};' if mode in('outer','struct') else f'let us = {s0};')
        o+=f'fn f({ap}x: u8, k: usize) -> T {{ {sp} {st} {ds} {after} {end} }}\n'
    o+='fn main() -> unit {\n'
    for n,(x,k,e) in enumerate(inputs):
        if A:
            o+=f'let xs{n} = Array<u8, 3>{{u8(1), u8(2), u8(3)}}; let ys{n} = Array<u8, 3>{{u8(4), u8(5), u8(6)}};\n'
            o+=f'let o{n} = loan_write(xs{n}) {{ |a| loan_write(ys{n}) {{ |b| f(a, b, u8({x}), usize({k})) }} }};\n'
            for q in(0,1,2): o+=f'let x{n}{q} = loan_read(xs{n}) {{ |a| read(element(array_span(a), usize({q}))) }}; assert(x{n}{q} == u8({e[4+q]})); let y{n}{q} = loan_read(ys{n}) {{ |a| read(element(array_span(a), usize({q}))) }}; assert(y{n}{q} == u8({e[7+q]}));\n'
        else: o+=f'let o{n} = f(u8({x}), usize({k}));\n'
        for q in V: o+=f'let {q}{n} = o{n}@{q}; assert({q}{n} == u8({e[V.index(q)]}));\n'
    return o+'unit }\n'
def gen(seed):
    r=random.Random(seed); sums=r.random()<.5; arr=r.random()<.35
    p=dict(init=[r.choice([0,1,3,'x']) for _ in V],s0=r.choice('ABC'),sums=sums,arr=arr)
    p['body']=[gstmt(r,2,[],sums,arr) for _ in range(r.randrange(1,6))]
    p['after']=[q for q in [gstmt(r,0,[],False,False) for _ in range(r.randrange(0,3))]]
    return p
def sh(*c,t=20):
    try: q=subprocess.run(c,capture_output=True,timeout=t); return q.returncode,q.stdout,q.stderr.decode(errors='replace')
    except subprocess.TimeoutExpired: return -9,b'','timeout'
def one(a):
    bin,seed,d,ne=a; p=gen(seed); trap=False; ins=[]
    for x in(0,1,7,255):
        for k in(0,1,2,3,4):
            try: e=run(p,x,k); ins.append((x,k,e))
            except Trap: trap=True
    ins=ins[seed%3::3] if len(ins)>7 else ins
    if p["arr"]: ins=ins[seed%2::2]
    res={}; out=[]
    for m in MODES:
        if p['sums'] and m in('refs','fieldrefs'): continue
        src=render(p,m,ins); f=f'{d}/{seed}-{m}.nl'; open(f,'w').write(src)
        rc,c,err=sh(bin,f); line=next((l for l in err.split('\n') if 'error' in l),'')
        code=line[line.find('['):line.find(']')+1]; res[m]=code or 'ok'; keep=False
        if rc in(-9,) or rc>100 or rc<0: out.append((seed,m,'CRASH',err[-200:])); keep=True
        if 'P3-INTERNAL' in line: out.append((seed,m,'INTERNAL',line[-120:])); keep=True
        if rc!=0 and sh(bin,'--check',f)[0]==0: out.append((seed,m,'C17',line[-120:])); keep=True
        if rc==0 and trap: out.append((seed,m,'UNSOUND','')); keep=True
        if rc==0 and seed%ne==0:
            cf=f'{d}/{seed}-{m}.c'; open(cf,'wb').write(c)
            for o in(['-O0','-fsanitize=address,undefined','-fno-sanitize-recover=all'],['-O2','-fno-ipa-modref']):
                q=sh('gcc','-std=c17','-Wall','-Wextra','-Werror','-pedantic',*o,cf,'-o',cf[:-2],t=60)
                if q[0]: out.append((seed,m,'C17','gcc '+q[2][:200])); keep=True; break
                z=sh(cf[:-2])
                if z[0]: out.append((seed,m,'VALUE',f'{o[0]} rc={z[0]} {z[2][-200:]}')); keep=True; break
            for e in(cf,cf[:-2]):
                if os.path.exists(e): os.remove(e)
        if not keep: res[m]=(res[m]); 
    acc={m for m in res if res[m]=='ok'}
    if acc and len(acc)<len(res): out.append((seed,'','MODE',str(res)))
    if not any(o[2]!='x' for o in out):
        for m in res: os.remove(f'{d}/{seed}-{m}.nl')
    return trap,res,out
if __name__=='__main__':
    bin,st,n,d=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; ne=int(sys.argv[5]) if len(sys.argv)>5 else 1
    os.makedirs(d,exist_ok=True); cnt={}; codes={}
    with ThreadPoolExecutor(4) as ex:
        for trap,res,out in ex.map(one,[(bin,s,d,ne) for s in range(st,st+n)]):
            for m,c in res.items(): codes[('trap' if trap else 'safe',c)]=codes.get(('trap' if trap else 'safe',c),0)+1
            for o in out:
                cnt[o[2]]=cnt.get(o[2],0)+1
                if cnt[o[2]]<=6 or o[2] in('UNSOUND','VALUE','CRASH'): print(*o,flush=True)
    print(cnt); 
    for k,v in sorted(codes.items(),key=lambda z:-z[1]): print(k,v)
