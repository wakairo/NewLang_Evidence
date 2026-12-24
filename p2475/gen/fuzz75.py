"""Random link programs against a path-enumerating oracle.
accept + unsafe = false acceptance. usage: fuzz56.py COMPILER N SEED [native]   env NL_PROTO_NAIVE=1 for the mutant"""
import random,sys,os,subprocess,re,collections,tempfile
SPLIT=os.environ.get('SPLIT','1')=='1'; LOOP=os.environ.get('LOOP','0')=='1'
from concurrent.futures import ThreadPoolExecutor
O='Option<ptr<Node>>'; NONE=O+'::None'
HEAD=f'struct Node {{ next: {O}, prev: {O}, payload: u8 }}\n'+'''
fn insque(e: ptr<Node>, pred: Option<ptr<Node>>, s: ref<read,LifetimeDomain>) -> unit {
    match pred {
        None => { let w = ref_from_ptr(write, e, s); let o1 = replace(w@prev, Option<ptr<Node>>::None); let o2 = replace(w@next, Option<ptr<Node>>::None); unit },
        Some(p) => {
            let wp = ref_from_ptr(write, p, s); let we = ref_from_ptr(write, e, s);
            let o1 = replace(we@next, read(wp@next)); let o2 = replace(we@prev, Option<ptr<Node>>::Some(p)); let o3 = replace(wp@next, Option<ptr<Node>>::Some(e));
            match read(we@next) { None => { unit }, Some(n) => { let wn = ref_from_ptr(write, n, s); let o4 = replace(wn@prev, Option<ptr<Node>>::Some(e)); unit }, }
        },
    }
}
fn remque(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {
    let r = ref_from_ptr(read, e, s); let next = read(r@next); let prev = read(r@prev);
    match next { None => { unit }, Some(n) => { let wn = ref_from_ptr(write, n, s); let o1 = replace(wn@prev, prev); unit }, };
    match prev { None => { unit }, Some(p) => { let wp = ref_from_ptr(write, p, s); let o2 = replace(wp@next, next); unit }, }
}
fn maybe1(on: bool, e: ptr<Node>, p: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { insque(e, Option<ptr<Node>>::Some(p), s) } else { unit } }
fn maybe2(on: bool, e: ptr<Node>, p: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { insque(e, Option<ptr<Node>>::Some(p), s); return unit; } else { unit }; unit }
fn maybe3(on: bool, e: ptr<Node>, p: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { unit } else { return unit; }; insque(e, Option<ptr<Node>>::Some(p), s) }
fn maybev(on: bool, e: ptr<Node>, p: ptr<Node>, x: u8, y: u8, s: ref<read,LifetimeDomain>) -> u8 { if (on) { insque(e, Option<ptr<Node>>::Some(p), s); return x; } else { unit }; y }
fn off1(on: bool, e: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { remque(e, s) } else { unit } }
fn pick1(on: bool, p: ptr<Node>, q: ptr<Node>) -> ptr<Node> { if (on) { p } else { q } }
fn pick2(on: bool, p: ptr<Node>, q: ptr<Node>) -> ptr<Node> { if (on) { return p; } else { unit }; q }
fn picko(on: bool, p: Option<ptr<Node>>, q: Option<ptr<Node>>) -> Option<ptr<Node>> { if (on) { return p; } else { unit }; q }
'''
class G:
    def __init__(s,r): s.r=r; s.n=0; s.x=3; s.leak=False
    def f(s,p): s.n+=1; return f'{p}{s.n}'
    def block(s,depth,live,locs,ptrs,size,both=()):
        r=s.r; out=[]; live=list(live); locs=list(locs); ptrs=list(ptrs)
        for _ in range(size):
            k=r.random(); val=lambda: r.choice(([None] if r.random()<.35 else [])+[('n',i) for i in live]*2+[('l',l) for l in locs])
            if LOOP and depth<2 and r.random()<.18:
                out.append(('loop',r.random()<.8,s.block(depth+1,live,locs,ptrs,r.randint(1,4))))
            elif SPLIT and r.random()<.3 and len(live)>1:
                e,p=r.sample(live,2); j=r.random()
                if j<.25: out.append(('ins',e,p))
                elif j<.45: out.append(('rem',e))
                elif j<.85: out.append(('mins',s.f('y'),r.random()<.5,e,p,r.randint(0,7)))
                else: out.append(('mrem',r.random()<.5,e))
                if j>.45 and r.random()<.6 and e in both and e: out.append(('rem',e)); out.append(('free',e)); live.remove(e)
            elif k<.27: out.append(('link',r.choice([0,0,0]+live),r.choice(['next','next','prev']),val()))
            elif k<.42: l=s.f('l'); out.append(('get',l,r.choice([0,0]+live),r.choice(['next','next','prev']))); locs.append(l)
            elif k<.57 and locs: out.append(('fol',s.f('x'),r.choice(locs)))
            elif k<.63: q=s.f('q'); out.append(('selp',q,r.random()<.5,r.choice(live),r.choice(live))); ptrs.append(q)
            elif k<.68: l=s.f('l'); out.append(('sell',l,r.random()<.5,val(),val())); locs.append(l)
            elif k<.74 and ptrs: out.append(('rdp',s.f('x'),r.choice(ptrs)))
            elif k<.77 and ptrs: l=s.f('l'); out.append(('getp',l,r.choice(ptrs))); locs.append(l)
            elif k<(.82 if s.leak else .89) and depth<3:
                gone=[i for i in live if i in both and i]; fr=[r.choice(gone)] if gone and r.random()<.5 else []
                a=s.block(depth+1,live,locs,ptrs,r.randint(0,3)); b=s.block(depth+1,live,locs,ptrs,r.randint(0,3))
                for i in fr: a.append(('free',i)); b.append(('free',i)); live.remove(i)
                out.append(('if',r.random()<.5,a,b))
            elif k<(1 if s.leak else .97) and depth<3:
                x=s.x; s.x+=1; b=s.block(depth+1,live+[x],locs,ptrs,r.randint(0,4))
                if s.leak and r.random()<.6: b.append(('link',0,'next',('n',x)))
                if s.leak and r.random()<.6: l,m=s.f('l'),s.f('x'); b=[('get',l,0,'next'),('fol',m,l)]+b
                out.append(('alloc',x,b+[('free',x)]))
            elif [i for i in live if i in both and i]:
                i=r.choice([i for i in live if i in both and i]); live.remove(i); out.append(('free',i))
        return out
def make(seed):
    r=random.Random(seed); g=G(r); dom={i:'life' for i in range(200)}
    if r.random()<.25: dom[2]='d2'
    g.leak=seed%2==1 # odd seeds: links start empty and arm nodes leak
    pre=[] if g.leak else [('link',i,f,('n',r.choice([0,1,2]))) for i in range(3) for f in ('next','prev')]
    return pre+g.block(0,[0,1,2],[],[],r.randint(4,11),(1,2)),dom
def freed(b): return {s[1] for s in b if s[0]=='free'}|{i for s in b if s[0]=='if' for i in freed(s[2])&freed(s[3])}
# --- oracle: every choice of every IF and trial is a path
class Ev(Exception): pass
def runpath(prog,choose,dom):
    alive={}; mem={}; env={}; bad=[]; vals={}
    inc=[0]
    def born(x): inc[0]+=1; name[x]=inc[0]; alive[inc[0]]=x; mem[inc[0]]={'next':None,'prev':None}
    name={}
    for i in range(3): born(i)
    v=lambda t: None if t is None else name[t[1]] if t[0]=='n' else env[t[1]]
    def put(k,x): vals[k]=x if vals.get(k,x)==x else None
    def deref(i,why):
        if i not in alive: bad.append(('stale',why)); raise Ev
        if dom[alive[i]]!='life': bad.append(('domain',why)); raise Ev
    def ins(e,p,s):
        e,p=name[e],name[p]; deref(p,s); deref(e,s)
        mem[e]['next']=mem[p]['next']; mem[e]['prev']=p; mem[p]['next']=e
        n=mem[e]['next']
        if n is not None: deref(n,s); mem[n]['prev']=e
    def rem(e,s):
        e=name[e]; deref(e,s); n,p=mem[e]['next'],mem[e]['prev']
        if n is not None: deref(n,s); mem[n]['prev']=p
        if p is not None: deref(p,s); mem[p]['next']=n
    def go(b):
        for s in b:
            o=s[0]
            if o=='link': mem[name[s[1]]][s[2]]=v(s[3])
            elif o=='get': env[s[1]]=mem[name[s[2]]][s[3]]
            elif o=='fol':
                t=env[s[2]]
                if t is None: put(s[1],0)
                else: deref(t,s); put(s[1],alive[t]+1)
            elif o=='selp': env[s[1]]=name[s[3] if choose(s,s[2]) else s[4]]
            elif o=='sell': env[s[1]]=v(s[3] if choose(s,s[2]) else s[4])
            elif o=='rdp': deref(env[s[2]],s); put(s[1],alive[env[s[2]]]+1)
            elif o=='getp': deref(env[s[2]],s); env[s[1]]=mem[env[s[2]]]['next']
            elif o=='if': go(s[2] if choose(s,s[1]) else s[3])
            elif o=='loop':
                if choose(s,s[1]): go(s[2]); go(s[2])
            elif o=='alloc':
                if choose(s,True): born(s[1]); go(s[2])
            elif o=='ins': ins(s[1],s[2],s)
            elif o=='rem': rem(s[1],s)
            elif o=='mins':
                t=choose(s,s[2])
                if t: ins(s[3],s[4],s)
                put(s[1],20 if t else 30)
            elif o=='mrem':
                if choose(s,s[1]): rem(s[2],s)
            elif o=='free': del alive[name[s[1]]]
    try: go(prog)
    except Ev: pass
    return bad,vals
def oracle(prog,dom,cap=4096):
    kinds=set(); stack=[[]]; n=0
    while stack:
        pre=stack.pop(); n+=1
        if n>cap: return None
        used=[]
        def ch(s,_):
            i=len(used); c=pre[i] if i<len(pre) else True; used.append(c); return c
        b,_=runpath(prog,ch,dom)
        for i in range(len(pre),len(used)): stack.append(used[:i]+[False])
        kinds|={x[0] for x in b}
    return kinds
def concrete(prog,dom): return runpath(prog,lambda s,c:c,dom)[1]
def emit(prog,dom,vals):
    c=[0]
    def u(p='t'): c[0]+=1; return f'{p}{c[0]}_'
    w=lambda t: NONE if t is None else f'{O}::Some(p{t[1]})' if t[0]=='n' else t[1]
    D=lambda x: dom[x]
    def fr(x): return f'let e{x} = loan_exclusive_read({D(x)}) {{ |z| destroy(p{x}, z) }}; let f{x} = erase_slot<Node>(e{x}); deallocate(al{x}, f{x});\n'
    def cond(t): k=u('k'); b=u('b'); return f'let {k} = loan_read(life) {{ |s| let r = ref_from_ptr(read, p0, s); read(r@payload) }};\nlet {b} = {k} == u8({1 if t else 99});\n',b
    def chk(x): return f'assert({x} == u8({vals[x]}));\n' if vals.get(x) is not None else ''
    def al(x,body,fail,fresh):
        return f'match try_allocate_one<Node>() {{ None => {{ {fail}unit }}, Some(g{x}) => {{\n'+(f'let {D(x)} = lifetime_domain(); ' if fresh else '')+f'let OneBacking {{ allocation, raw }} = g{x}; let al{x} = allocation; let v{x} = into_slot<Node>(raw);\nlet p{x} = loan_read({D(x)}) {{ |s| initialize(v{x}, Node {{ next: {NONE}, prev: {NONE}, payload: u8({x+1}) }}, s) }};\n'+body+('' if body.endswith('}, }') else 'unit ')+'}, }'
    def go(b):
        o=''
        for s in b:
            k=s[0]
            if k=='link': o+=f'let {u()} = loan_read({D(s[1])}) {{ |s| let w = ref_from_ptr(write, p{s[1]}, s); replace(w@{s[2]}, {w(s[3])}) }};\n'
            elif k=='get': o+=f'let {s[1]} = loan_read({D(s[2])}) {{ |s| let r = ref_from_ptr(read, p{s[2]}, s); read(r@{s[3]}) }};\n'
            elif k=='fol': o+=f'let {s[1]} = match {s[2]} {{ None => {{ u8(0) }}, Some(q) => {{ loan_read(life) {{ |s| let r = ref_from_ptr(read, q, s); read(r@payload) }} }}, }};\n'+chk(s[1])
            elif k=='selp': a,b_=cond(s[2]); o+=a+f'let {s[1]} = '+(f'if ({b_}) {{ p{s[3]} }} else {{ p{s[4]} }};\n' if c[0]%3 or not SPLIT else f'pick{1+c[0]%2}({b_}, p{s[3]}, p{s[4]});\n')
            elif k=='sell': a,b_=cond(s[2]); o+=a+f'let {s[1]} = '+(f'if ({b_}) {{ {w(s[3])} }} else {{ {w(s[4])} }};\n' if c[0]%3 or not SPLIT else f'picko({b_}, {w(s[3])}, {w(s[4])});\n')
            elif k=='rdp': o+=f'let {s[1]} = loan_read(life) {{ |s| let r = ref_from_ptr(read, {s[2]}, s); read(r@payload) }};\n'+chk(s[1])
            elif k=='getp': o+=f'let {s[1]} = loan_read(life) {{ |s| let r = ref_from_ptr(read, {s[2]}, s); read(r@next) }};\n'
            elif k=='if': a,b_=cond(s[1]); o+=a+f'if ({b_}) {{ {go(s[2])}unit }} else {{ {go(s[3])}unit }};\n'
            elif k=='ins': o+=f'let {u()} = loan_read(life) {{ |s| insque(p{s[1]}, {O}::Some(p{s[2]}), s) }};\n'
            elif k=='rem': o+=f'let {u()} = loan_read(life) {{ |s| remque(p{s[1]}, s) }};\n'
            elif k=='mins':
                a,b_=cond(s[2]); o+=a; e,p,w_=s[3:]; v_=s[1]
                call=f'insque(p{e}, {O}::Some(p{p}), s)'
                val=f'let {v_} = if ({b_}) {{ u8(20) }} else {{ u8(30) }};\n'
                if w_==0: o+=f'let {v_} = if ({b_}) {{ let {u()} = loan_read(life) {{ |s| {call} }}; u8(20) }} else {{ u8(30) }};\n'
                elif w_==1: o+=f'let {v_} = loan_read(life) {{ |s| if ({b_}) {{ {call}; u8(20) }} else {{ u8(30) }} }};\n'
                elif w_<5: o+=f'let {u()} = loan_read(life) {{ |s| maybe{w_-1}({b_}, p{e}, p{p}, s) }};\n'+val
                elif w_==5: o+=f'let {v_} = loan_read(life) {{ |s| maybev({b_}, p{e}, p{p}, u8(20), u8(30), s) }};\n'
                elif w_==6: q=u('o'); o+=f'let {q} = if ({b_}) {{ Option<u8>::Some(u8(20)) }} else {{ Option<u8>::None }};\nlet {v_} = match {q} {{ None => {{ u8(30) }}, Some(m) => {{ let {u()} = loan_read(life) {{ |s| {call} }}; m }}, }};\n'
                else: q=u('n'); o+=f'let {q} = {b_} == false;\nlet {v_} = if ({q}) {{ u8(30) }} else {{ let {u()} = loan_read(life) {{ |s| maybe1({b_} == {b_}, p{e}, p{p}, s) }}; u8(20) }};\n' if False else f'let {v_} = if ({b_}) {{ loan_read(life) {{ |s| maybev(true, p{e}, p{p}, u8(20), u8(30), s) }} }} else {{ u8(30) }};\n' if False else f'let {v_} = {{ let {q} = loan_read(life) {{ |s| maybev({b_}, p{e}, p{p}, u8(2), u8(3), s) }}; if ({q} == u8(2)) {{ u8(20) }} else {{ u8(30) }} }};\n'
                o+=chk(v_)
            elif k=='mrem': a,b_=cond(s[1]); o+=a+f'let {u()} = loan_read(life) {{ |s| off1({b_}, p{s[2]}, s) }};\n'
            elif k=='loop':
                a,b_=cond(s[1]); i=u('i'); n=u('n'); o+=a+f'let {n} = if ({b_}) {{ usize(2) }} else {{ usize(0) }};\nloop ({i} = usize(0)) {{ if ({i} < {n}) {{\n{go(s[2])}continue({i} + usize(1));\n}} else {{ break unit; }} }};\n'
            elif k=='alloc': o+=al(s[1],go(s[2]),'',False)+';\n'
            elif k=='free': o+=fr(s[1])
        return o
    d2=dom[2]!='life'; fin='finalize_domain(life);\n'; e2=f'finalize_domain({dom[2]});\n' if d2 else ''
    gone=freed(prog); tail=(''if 2 in gone else fr(2))+e2+('' if 1 in gone else fr(1))+fr(0)+fin
    return HEAD+'fn main() -> unit {\n'+al(0,al(1,al(2,go(prog)+tail,fr(1)+fr(0)+fin,d2),fr(0)+fin,False),'',True)+'\n}\n'
def one(a):
    NLC,seed,nat=a; prog,dom=make(seed); kinds=oracle(prog,dom)
    if kinds is None: return seed,'cap','',''
    src=emit(prog,dom,concrete(prog,dom) if not kinds else {}); d=f'{TMP}/{seed}'; open(d+'.nl','w').write(src)
    q=subprocess.run([NLC,d+'.nl'],capture_output=True,text=True,env=dict(os.environ,NL_PROTO_REPR='u')); m=re.search(r'error\((\w+)\)\[([^\]]+)\]',q.stderr)
    v='ACCEPT' if q.returncode==0 or (m and 'BACKEND' in m[2]) else m[2] if m else f'?{q.returncode}'
    n=''
    if nat and q.returncode==0 and not kinds:
        open(d+'.c','w').write(q.stdout); g=subprocess.run(['gcc-14','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'.c','-o',d+'.x'],capture_output=True,text=True)
        p=subprocess.run([d+'.x'],capture_output=True,text=True) if g.returncode==0 else g; n='native ok' if p.returncode==0 else 'NATIVE BAD '+p.stderr[:200]
        if g.returncode==0: os.unlink(d+'.x')
    elif v=='ACCEPT' and q.returncode: n='C17 stop'
    if not kinds and v!='ACCEPT': n=m[1] if m else '?'
    return seed,'safe' if not kinds else '+'.join(sorted(kinds)),v,n
if __name__=='__main__':
    TMP=tempfile.mkdtemp(dir='/tmp/s'); N,S=int(sys.argv[2]),int(sys.argv[3])
    with ThreadPoolExecutor(4) as ex: res=list(ex.map(one,[(sys.argv[1],S+i,len(sys.argv)>4) for i in range(N)]))
    ct=collections.Counter(r[1:] for r in res)
    for k,v in sorted(ct.items()): print(v,*k,sep='\t')
    ex={}
    for r in res: ex.setdefault(r[1:3],r[0])
    print('dir',TMP,'first seeds',ex)
    print('native bad',[r[0] for r in res if 'BAD' in r[3]])
