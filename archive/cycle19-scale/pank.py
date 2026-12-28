"""A small interpreter for the part of Pank that the programs here use. It is written from
the specification, not from the compiler, and says "no" when a run breaks a condition of an
operation (range, bounds, division, type, use after release, a leak).
It checks the form too: * / % before + - before one comparison (A12; no shifts here), no `else if`, no call in `assert`,
one `@`, `;` where the grammar has it. It does not check what must be provable.
  Program(text).call(name, args) ; .unrun() gives the lines of the arms that never ran."""
import re, sys
sys.setrecursionlimit(20000)
class Bad(Exception): pass          # the text is not in the grammar
class Trap(Exception): pass         # a condition is broken in this run
RANGE={}
for b in (8,16,32,64): RANGE['u%d'%b]=(0,2**b-1); RANGE['i%d'%b]=(-2**(b-1),2**(b-1)-1); RANGE['m%d'%b]=(0,2**b-1)
RANGE['usize']=(0,2**64-1); RANGE['byte']=(0,255)
WORDS={'fn','let','return','match','if','else','loop','continue','break'}
CORE=set(RANGE)|{'bool','unit','true','false'}
TOK=re.compile(r'\s+|//[^\n]*|(\d+)|([A-Za-z_]\w*)|(->|=>|::|==|!=|<=|>=|&&|\|\||<<|>>|[-+*/%<>=(){},;:@|!])')
def lex(s):
    out=[];i=0;line=1
    while i<len(s):
        m=TOK.match(s,i)
        if not m: raise Bad(f'{line}: character {s[i]!r}')
        t=m.group(0)
        if m.lastindex: out.append((['','n','w','p'][m.lastindex],t,line))
        line+=t.count('\n'); i=m.end()
    out.append(('e','',line)); return out
class P:
    def __init__(s,text): s.t=lex(text); s.i=0; s.fns={}; s.structs={}; s.sums={}; s.arms={}; s.top()
    def pk(s,k=0): return s.t[min(s.i+k,len(s.t)-1)][1]
    def line(s): return s.t[s.i][2]
    def no(s,why): raise Bad(f'{s.line()}: {why} at {s.pk()!r}')
    def eat(s,x):
        if s.pk()!=x: s.no(f'expected {x!r}')
        s.i+=1
    def got(s,x):
        if s.pk()==x: s.i+=1; return True
        return False
    def name(s,bind=False):
        k,t,_=s.t[s.i]
        if k!='w': s.no('expected a name')
        if bind and (t in WORDS or t in CORE): s.no('a reserved name')
        s.i+=1; return t
    def ty(s):
        n=s.name()
        if s.got('<'):
            a=[s.pk() if s.t[s.i][0]=='n' else None]
            def one():
                if s.t[s.i][0]=='n': s.i+=1; return s.t[s.i-1][1]
                return s.ty()
            a=[one()]
            while s.got(','): a.append(one())
            if s.pk()=='>>': k,_,l=s.t[s.i]; s.t[s.i]=(k,'>',l)
            else: s.eat('>')
            return n+'<'+','.join(a)+'>'
        return n
    def top(s):
        while s.pk():
            ex=False
            if s.pk()=='export': s.i+=1; s.eat('('); s.eat('c'); s.eat(')'); ex=True
            w=s.name(); l=s.line()
            n=s.name(True)
            if n in s.fns or n in s.structs or n in s.sums: s.no('declared twice')
            if w=='struct':
                s.eat('{'); f=[]
                while not s.got('}'):
                    a=s.name(); s.eat(':'); f.append((a,s.ty()))
                    if s.pk()!='}': s.eat(',')
                s.structs[n]=f
            elif w=='sum':
                s.eat('{'); v={}
                while not s.got('}'):
                    a=s.name(); v[a]=None
                    if s.got('('): v[a]=s.ty(); s.eat(')')
                    if s.pk()!='}': s.eat(',')
                s.sums[n]=v
            elif w=='fn':
                s.eat('('); ps=[]
                while not s.got(')'):
                    if ps: s.eat(',')
                    if ex and s.pk()=='nonnull' and s.pk(1)!=':': s.i+=1
                    a=s.name(True); s.eat(':'); ps.append((a,s.ty()))
                s.eat('->'); r=s.ty(); s.fns[n]=(ps,r,s.block(),ex)
            else: s.no('expected a declaration')
    def block(s):
        l=s.line(); s.eat('{'); it=[]; tail=None
        while not s.got('}'):
            l2=s.line(); w=s.pk()
            if w=='let':
                s.i+=1
                if s.got('('):
                    ns=[s.name(True)]
                    while s.got(','): ns.append(s.name(True))
                    s.eat(')'); s.no('take is not used here')
                n=s.name()
                if s.got('{'):
                    fs=[]
                    while not s.got('}'):
                        f=s.name(); fs.append((f, s.name(True) if s.got(':') else f))
                        if s.pk()!='}': s.eat(',')
                    s.eat('='); it.append(('open',l2,n,fs,s.expr()))
                else:
                    if n in WORDS or n in CORE: s.no('a reserved name')
                    s.eat('='); it.append(('let',l2,n,s.expr()))
                s.eat(';')
            elif w in('return','break'): s.i+=1; it.append((w,l2,s.expr())); s.eat(';')
            elif w=='continue':
                s.i+=1; s.eat('('); a=[]
                while not s.got(')'):
                    if a: s.eat(',')
                    a.append(s.expr())
                s.eat(';'); it.append((w,l2,a))
            else:
                e=s.expr()
                if s.got(';'): it.append(('do',l2,e))
                else:
                    if s.pk()!='}': s.no("expected ';' or '}'")
                    tail=e
        b=('block',l,it,tail); s.arms[id(b)]=[b,0]; return b
    def expr(s):
        l=s.line(); a=s.cmp(); w=s.pk()
        if w in('&&','||'):
            xs=[a]
            while s.got(w): xs.append(s.cmp())
            if s.pk() in('&&','||'): s.no('&& with ||')
            for x in xs:
                if x[0] in('block','if','match','loop'): s.no('this can not stand beside && or ||')
            return ('logic',l,w,xs)
        return a
    def cmp(s):
        l=s.line(); a=s.add(); w=s.pk()
        if w in ('==','!=','<','<=','>','>='):
            s.i+=1; b=s.add()
            if s.pk() in ('==','!=','<','<=','>','>='): s.no('a second comparison')
            return ('op',l,w,a,b)
        return a
    def add(s):
        l=s.line(); a=s.mul()
        while s.pk() in ('+','-'): w=s.pk(); s.i+=1; a=('op',l,w,a,s.mul())
        return a
    def mul(s):
        l=s.line(); a=s.prim()
        while s.pk() in ('*','/','%'): w=s.pk(); s.i+=1; a=('op',l,w,a,s.prim())
        return a
    def prim(s):
        k,t,l=s.t[s.i]
        if t=='{': return s.block()
        if t=='-': s.i+=1; return ('neg',l,s.prim())
        if t=='!': s.i+=1; return ('not',l,s.prim())
        if k!='w': s.no('expected an expression')
        if t=='if':
            s.i+=1; s.eat('('); c=s.expr(); s.eat(')'); a=s.block(); s.eat('else')
            if s.pk()=='if': s.no('else if')
            return ('if',l,c,a,s.block())
        if t=='loop':
            s.i+=1; s.eat('('); ps=[]
            while not s.got(')'):
                if ps: s.eat(',')
                n=s.name(True); s.eat('='); ps.append((n,s.expr()))
            return ('loop',l,ps,s.block())
        if t=='match':
            s.i+=1; e=s.expr(); s.eat('{'); arms={}
            while not s.got('}'):
                v=s.name(); b=None
                if s.got('('): b=s.name() if s.pk()=='_' else s.name(True); s.eat(')')
                if v in arms: s.no('the arm stands twice')
                s.eat('=>'); arms[v]=(b,s.block()); s.eat(',')
            return ('match',l,e,arms)
        if t in WORDS: s.no('not an expression')
        s.i+=1; n=s.pk()
        if t in('unit','true','false'): return ('lit',l,{'unit':None,'true':True,'false':False}[t])
        if t in RANGE and n=='(':
            s.i+=1; neg=False
            if (s.pk()=='-' and s.t[s.i+1][0]=='n') or s.t[s.i][0]=='n':
                neg=s.got('-'); v=int(s.pk()); s.i+=1; v=-v if neg else v; s.eat(')')
                if t=='byte' or not RANGE[t][0]<=v<=RANGE[t][1]: s.no('literal')
                return ('lit',l,(t,v))
            e=s.expr(); s.eat(')'); return ('conv',l,t,e)
        if t in('loan_read','loan_write') and n=='(':
            s.i+=1; x=s.name(); f=s.name() if s.got('@') else None; s.eat(')'); s.eat('{'); s.eat('|'); b=s.name(True); s.eat('|')
            s.i-=1; k_,_,l_=s.t[s.i]; s.t[s.i]=(k_,'{',l_); return ('loan',l,t[5:],x,f,b,s.block())
        if n=='<' and t in('Option','Array','try_heap_array','Result'):
            s.i-=1; ty=s.ty(); n=s.pk()
            if t=='try_heap_array': s.eat('('); e=s.expr(); s.eat(')'); return ('alloc',l,ty[15:-1],e)
            if t=='Array':
                s.eat('{'); xs=[]
                while not s.got('}'):
                    if xs: s.eat(',')
                    xs.append(s.expr())
                return ('array',l,ty,xs)
            t=ty
        if n=='::':
            s.i+=1; v=s.name(); e=None
            if s.got('('): e=s.expr(); s.eat(')')
            return ('make',l,t,v,e)
        if n=='(':
            s.i+=1; a=[]
            while not s.got(')'):
                if a: s.eat(',')
                a.append(s.expr())
            if s.pk()=='@': s.no('@ after a call')
            if t=='assert' and s.calls(a): s.no('a call in assert')
            return ('call',l,t,a)
        if n=='{' and t[0].isupper():
            s.i+=1; f=[]
            while not s.got('}'):
                a=s.name(); s.eat(':'); f.append((a,s.expr()))
                if s.pk()!='}': s.eat(',')
            return ('build',l,t,f)
        if n=='@':
            s.i+=1; f=s.name()
            if s.pk()=='@': s.no('a second @')
            return ('at',l,t,f)
        return ('name',l,t)
    def calls(s,x):
        return isinstance(x,(list,tuple)) and ((len(x)>2 and x[0]=='call' and x[2]!='len') or (len(x)>1 and x[0] in('loan','if','match','loop','block','alloc')) or any(s.calls(y) for y in x))
# ---- values. A number is (type, value); the rest are objects. A Cell is a place.
class Cell:
    __slots__=('v',)
    def __init__(s,v): s.v=v
class Rec:
    def __init__(s,t,f): s.t=t; s.f=f
class Arr:
    def __init__(s,t,c): s.t=t; s.c=c
class Heap:
    def __init__(s,t,c): s.t=t; s.c=c; s.live=True
class Var:
    def __init__(s,t,v,c): s.t=t; s.v=v; s.c=c
class Ref:
    def __init__(s,m,c): s.m=m; s.c=c
class Span:
    def __init__(s,m,t,c,o,n,h=None): s.m=m; s.t=t; s.c=c; s.o=o; s.n=n; s.h=h
def copy(v):
    if isinstance(v,Rec): return Rec(v.t,{k:Cell(copy(c.v)) for k,c in v.f.items()})
    if isinstance(v,Arr): return Arr(v.t,[Cell(copy(c.v)) for c in v.c])
    if isinstance(v,Var): return Var(v.t,v.v,v.c and Cell(copy(v.c.v)))
    return v
def tyof(v):
    if v is None: return 'unit'
    if isinstance(v,bool): return 'bool'
    if isinstance(v,tuple): return v[0]
    if isinstance(v,Heap): return 'HeapArray<%s>'%v.t
    if isinstance(v,Ref): return 'ref<%s,%s>'%(v.m,tyof(v.c.v))
    if isinstance(v,Span): return 'span<%s,%s>'%(v.m,v.t)
    return v.t
def split(t):
    a=t[t.index('<')+1:-1]; d=0
    for i,c in enumerate(a):
        d+=(c=='<')-(c=='>')
        if c==',' and d==0: return a[:i],a[i+1:]
    return a,None
class Ret(Exception): pass
class Brk(Exception): pass
class Cont(Exception): pass
class Program:
    def __init__(s,text): s.p=P(text); s.heaps=[]; s.steps=0; s.fail_alloc=False
    def trap(s,l,why): raise Trap(f'{l}: {why}')
    def fits(s,l,v,t,what):
        a=tyof(v)
        if a!=t:
            if a.replace('<write,','<read,',1)==t: 
                return Span('read',v.t,v.c,v.o,v.n,v.h) if isinstance(v,Span) else Ref('read',v.c)
            if isinstance(v,Var) and v.c and t.startswith('Option<span<read') and a==t.replace('read','write',1): s.trap(l,f'{what}: {a} is not {t}')
            s.trap(l,f'{what}: {a} is not {t}')
        return v
    def zero(s,t):
        if t in RANGE: return (t,0)
        if t=='bool': return False
        if t.startswith('Array<'):
            a,n=split(t); return Arr(t,[Cell(s.zero(a)) for _ in range(int(n))])
        if t in s.p.structs: return Rec(t,{k:Cell(s.zero(u)) for k,u in s.p.structs[t]})
        raise Bad('element type '+t)
    def call(s,name,args):
        s.heaps=[]; v=s.run(0,name,args)
        if any(h.live for h in s.heaps): s.trap(0,'an owner was not released')
        return v
    def run(s,l,name,args):
        ps,r,b,_=s.p.fns[name]
        if len(ps)!=len(args): s.trap(l,f'{name}: the number of arguments')
        env={n:Cell(s.fits(l,a,t,f'{name}: {n}')) for (n,t),a in zip(ps,args)}
        try: v=s.ev(b,env)
        except Ret as e: v=e.args[0]
        return s.fits(b[1],v,r,f'result of {name}')
    def num(s,l,t,v,why):
        if t[0]=='m': return (t,v%2**int(t[1:]))
        if not RANGE[t][0]<=v<=RANGE[t][1]: s.trap(l,why)
        return (t,v)
    def ref(s,l,v,m=None):
        if not isinstance(v,Ref): s.trap(l,'not a ref: '+tyof(v))
        if m=='write' and v.m!='write': s.trap(l,'the ref does not write')
        return v.c
    def alive(s,l,v):
        if isinstance(v,Heap) and not v.live: s.trap(l,'an owner is used after its end')
        return v
    def ev(s,e,env):
        k=e[0]; l=e[1]; s.steps+=1
        if k=='lit': return e[2]
        if k=='not':
            v=s.ev(e[2],env)
            if not isinstance(v,bool): s.trap(l,'! of a value that is not a bool')
            return not v
        if k=='name':
            if e[2] not in env: s.trap(l,'unknown name '+e[2])
            return copy(s.alive(l,env[e[2]].v))
        if k=='block':
            s.p.arms[id(e)][1]+=1; env=dict(env)
            for it in e[2]:
                w=it[0]
                if w=='let': v=s.ev(it[3],env); env[it[2]]=Cell(v)
                elif w=='do':
                    v=s.ev(it[2],env)
                    if 'HeapArray' in s.deep(tyof(v)): s.trap(it[1],'an owner is thrown away')
                elif w=='open':
                    v=s.ev(it[4],env)
                    if tyof(v)!=it[2] or sorted(f for f,_ in it[3])!=sorted(v.f): s.trap(it[1],'the pattern')
                    for f,n in it[3]: env[n]=v.f[f]
                elif w=='return': raise Ret(s.ev(it[2],env))
                elif w=='break': raise Brk(s.ev(it[2],env))
                else: raise Cont([s.ev(x,env) for x in it[2]])
            return s.ev(e[3],env) if e[3] else None
        if k=='if':
            c=s.ev(e[2],env)
            if not isinstance(c,bool): s.trap(l,'the condition is not a bool')
            return s.ev(e[3] if c else e[4],env)
        if k=='loop':
            vals=[s.ev(x,env) for _,x in e[2]]; ts=[tyof(v) for v in vals]
            while True:
                en=dict(env)
                for (n,_),v in zip(e[2],vals): en[n]=Cell(v)
                try: s.ev(e[3],en)
                except Brk as b: return b.args[0]
                except Cont as c:
                    vals=c.args[0]
                    if [tyof(v) for v in vals]!=ts: s.trap(l,'the values of continue')
                    continue
                s.trap(l,'the body of the loop ends')
        if k=='match':
            v=s.ev(e[2],env); m=None
            if isinstance(v,Ref): m=v.m; v=v.c.v
            if not isinstance(v,Var): s.trap(l,'match on '+tyof(v))
            if set(e[3])!=set(s.variants(v.t)): s.trap(l,'the arms of the match')
            b,body=e[3][v.v]
            if (b is None)!=(v.c is None): s.trap(l,'the payload of the arm')
            if b and b!='_': env=dict(env); env[b]=Cell(Ref(m,v.c)) if m else v.c
            return s.ev(body,env)
        if k=='op':
            a=s.ev(e[3],env); b=s.ev(e[4],env); o=e[2]
            if o in('==','!='):
                if tyof(a)!=tyof(b) or not isinstance(a,tuple): s.trap(l,f'{tyof(a)} {o} {tyof(b)}')
                return (a==b)==(o=='==')
            if not isinstance(a,tuple) or not isinstance(b,tuple): s.trap(l,'operands')
            t,x=a; u,y=b
            if o in('<<','>>'):
                if t[0]!='u' or t=='usize' or u!='usize': s.trap(l,'types of the shift')
                w=int(t[1:])
                if y>=w: s.trap(l,'the shift is too far')
                return (t,(x<<y)%2**w if o=='<<' else x>>y)
            if t!=u or t=='byte': s.trap(l,f'{t} {o} {u}')
            if o in('<','<=','>','>='):
                if t[0]=='m': s.trap(l,'order of m')
                return {'<':x<y,'<=':x<=y,'>':x>y,'>=':x>=y}[o]
            if o in('/','%'):
                if t[0]=='m': s.trap(l,'division of m')
                if y==0: s.trap(l,'division by 0')
                q=abs(x)//abs(y); q=q if (x<0)==(y<0) else -q
                return s.num(l,t,q if o=='/' else x-q*y,'the result does not fit')
            return s.num(l,t,{'+':x+y,'-':x-y,'*':x*y}[o],f'{x} {o} {y} does not fit {t}')
        if k=='neg':
            t,x=s.ev(e[2],env)
            if t[0]!='m': s.trap(l,'unary -')
            return s.num(l,t,-x,'')
        if k=='logic':
            for x in e[3]:
                v=s.ev(x,env)
                if not isinstance(v,bool): s.trap(l,'not a bool')
                if v!=(e[2]=='&&'): return v
            return v
        if k=='conv':
            v=s.ev(e[3],env); t=e[2]
            if not isinstance(v,tuple): s.trap(l,'conversion of '+tyof(v))
            if 'byte' in(t,v[0]) and {t,v[0]}!={'byte','u8'}: s.trap(l,'conversion of a byte')
            if t==v[0] or ('m' in(t[0],v[0][0]) and 'usize' not in(t,v[0])): s.trap(l,f'conversion of {v[0]} to {t}')
            if not RANGE[t][0]<=v[1]<=RANGE[t][1]: s.trap(l,f'{v[1]} does not fit {t}')
            return (t,v[1])
        if k=='at':
            if e[2] not in env: s.trap(l,'unknown name '+e[2])
            b=env[e[2]].v; r=isinstance(b,Ref); m=b.m if r else None
            if r: b=b.c.v
            if not isinstance(b,Rec) or e[3] not in b.f: s.trap(l,f'{tyof(b)} has no {e[3]}')
            c=b.f[e[3]]
            if r: return Ref(m,c)
            if isinstance(c.v,Heap): s.trap(l,'an owner is read out of a field')
            return copy(c.v)
        if k=='loan':
            if e[3] not in env: s.trap(l,'unknown name '+e[3])
            c=env[e[3]]
            if isinstance(c.v,(Ref,Span)): s.trap(l,'a loan of a ref')
            if e[4]: c=c.v.f[e[4]]
            s.alive(l,c.v); env=dict(env); env[e[5]]=Cell(Ref(e[2],c)); return s.ev(e[6],env)
        if k=='build':
            fs=s.p.structs.get(e[2])
            if fs is None or sorted(f for f,_ in fs)!=sorted(f for f,_ in e[3]): s.trap(l,'the fields of '+e[2])
            t=dict(fs); return Rec(e[2],{f:Cell(s.fits(l,s.ev(x,env),t[f],f)) for f,x in e[3]})
        if k=='array':
            a,n=split(e[2])
            if int(n)!=len(e[3]): s.trap(l,'the number of elements')
            return Arr(e[2],[Cell(s.fits(l,s.ev(x,env),a,'element')) for x in e[3]])
        if k=='make':
            vs=s.variants(e[2])
            if vs is None or e[3] not in vs or (vs[e[3]] is None)!=(e[4] is None): s.trap(l,f'{e[2]}::{e[3]}')
            return Var(e[2],e[3],Cell(s.fits(l,s.ev(e[4],env),vs[e[3]],e[3])) if e[4] else None)
        if k=='alloc':
            t,n=s.ev(e[3],env)
            if t!='usize': s.trap(l,'the number is not usize')
            ty='Option<HeapArray<%s>>'%e[2]
            if n>2**24 or s.fail_alloc: return Var(ty,'None',None)
            h=Heap(e[2],[Cell(s.zero(e[2])) for _ in range(n)]); s.heaps.append(h); return Var(ty,'Some',Cell(h))
        n=e[2]; a=[s.ev(x,env) for x in e[3]]
        if n in env: s.trap(l,n+' is not a function')
        if n in s.p.fns: return s.run(l,n,a)
        def want(c):
            if len(a)!=c: s.trap(l,n+': the number of arguments')
        if n=='assert':
            want(1)
            if a[0] is not True: s.trap(l,'assert')
            return None
        if n=='read':
            want(1); v=s.ref(l,a[0]).v
            if 'HeapArray' in s.deep(tyof(v)): s.trap(l,'an owner is read')
            return copy(v)
        if n in('store','replace'):
            want(2); c=s.ref(l,a[0],'write'); old=c.v; s.fits(l,a[1],tyof(old),n)
            if n=='store' and 'HeapArray' in s.deep(tyof(old)): s.trap(l,'store of an owner')
            if isinstance(old,Rec):
                old=copy(old)
                for f in c.v.f: c.v.f[f].v=a[1].f[f].v
            elif isinstance(old,Arr):
                old=copy(old)
                for x,y in zip(c.v.c,a[1].c): x.v=y.v
            else: c.v=a[1]
            return old if n=='replace' else None
        if n=='swap':
            want(2); x=s.ref(l,a[0],'write'); y=s.ref(l,a[1],'write')
            if tyof(x.v)!=tyof(y.v): s.trap(l,'swap')
            x.v,y.v=y.v,x.v; return None
        if n=='release_heap':
            want(1)
            if not isinstance(a[0],Heap): s.trap(l,'release_heap of '+tyof(a[0]))
            s.alive(l,a[0]).live=False; return None
        if n=='array_span':
            want(1); v=s.alive(l,s.ref(l,a[0]).v)
            if not isinstance(v,(Arr,Heap)): s.trap(l,'array_span of '+tyof(v))
            return Span(a[0].m,v.t if isinstance(v,Heap) else split(v.t)[0],v.c,0,len(v.c),v if isinstance(v,Heap) else None)
        if n in('len','element','subspan','copy_elements'):
            for x in a[:2 if n=='copy_elements' else 1]:
                if not isinstance(x,Span): s.trap(l,n+' of '+tyof(x))
                s.alive(l,x.h)
            x=a[0]
            if n=='len': want(1); return ('usize',x.n)
            for y in a[1:]:
                if n!='copy_elements' and tyof(y)!='usize': s.trap(l,n+': '+tyof(y))
            if n=='element':
                want(2)
                if a[1][1]>=x.n: s.trap(l,f'element {a[1][1]} of {x.n}')
                return Ref(x.m,x.c[x.o+a[1][1]])
            if n=='subspan':
                want(3); f,c=a[1][1],a[2][1]
                if f>x.n or c>x.n-f: s.trap(l,f'subspan {f},{c} of {x.n}')
                return Span(x.m,x.t,x.c,x.o+f,c,x.h)
            want(2); y=a[1]
            if x.m!='write' or x.t!=y.t or x.n!=y.n: s.trap(l,'copy_elements')
            vs=[copy(y.c[y.o+i].v) for i in range(y.n)]
            for i,v in enumerate(vs): x.c[x.o+i].v=v
            return None
        s.trap(l,'unknown function '+n)
    def deep(s,t):
        if t in s.p.structs: return ' '.join(s.deep(u) for _,u in s.p.structs[t])
        if t in s.p.sums: return ' '.join(s.deep(u) for u in s.p.sums[t].values() if u)
        if t.startswith(('ref<','span<')): return ''
        if t.startswith('Option<'): return s.deep(t[7:-1])
        return t
    def variants(s,t):
        if t.startswith('Option<'): return {'None':None,'Some':t[7:-1]}
        if t.startswith('Result<'): a,b=split(t); return {'Ok':a,'Err':b}
        return s.p.sums.get(t)
    def unrun(s): return sorted({b[1] for b,n in s.p.arms.values() if n==0})
# ---- the same call in the interpreter and in the C that the compiler makes.
# An argument: 5 | True | ('in',type,[...]) | ('out',type,[...]) | ('ref',type,value)
def lift(t,v): return v if t=='bool' else (t,v)
def interpret(p,name,args):
    ps=p.p.fns[name][0]; a=[]; outs=[]
    for x,(n,t) in zip(args,ps):
        if isinstance(x,tuple):
            if x[0]=='ref': c=Cell(lift(x[1],x[2])); a.append(Ref('write',c)); outs.append([c])
            else:
                c=[Cell(lift(x[1],v)) for v in x[2]]; a.append(Span('read' if x[0]=='in' else 'write',x[1],c,0,len(c)))
                if x[0]=='out': outs.append(c)
        else: a.append(lift(t,x))
    r=p.call(name,a); f=lambda v: v[1] if isinstance(v,tuple) else v
    return f(r),[[f(c.v) for c in o] for o in outs]
