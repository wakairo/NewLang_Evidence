"""Decide whether a Pank Minus 0.7 program is safe, from its text alone. No compiler is used.
judge(text) -> dict(verdict='safe'|'unsafe'|'cap', errors=[{kind,line,col,fn,calls,phase}], paths, unrun)
1. static: exact types, affine use of non-Copy values on every arm (use after move, leak, join mismatch, loop capture, ref escape, loan conflict).
2. dynamic: every outcome of every try_allocate_one is a path; each path runs the program and stops at its first wrong operation.
   Paths whose remaining program sees the same state are merged between the statements of main (their number is kept).
Fifth version (#2509): HeapArray<T>, try_heap_array, release_heap (spec 3.2c of DI-050), products that own them, renaming in a pattern.
Fourth version (#2509): loans of one field of a Copy product.
Third version (#2503): span and Option<span> as parameters (§25.11), weakening of write to read (§25.8), loans of Copy locals, fields of elements.
Second version (#2494): arrays, spans, element, subspan, all integer operators, conversions, mN, shifts, && and ||.
Only the source forms listed in the README are parsed; anything else raises Unsupported (not a verdict)."""
import re,sys,json
sys.setrecursionlimit(20000)
class Unsupported(Exception): pass
class Bad(Exception):
    def __init__(s,kind,pos,msg=''): s.kind,s.pos,s.msg=kind,pos,msg
TOK=re.compile(r'(//[^\n]*)|(\s+)|(->|::|==|!=|<=|>=|&&|\|\||[A-Za-z_]\w*|\d+|[{}()<>\[\],;:|@=+\-*/%!.])')
INT={'u8':8,'u16':16,'u32':32,'u64':64,'usize':64,'m8':8,'m16':16,'m32':32,'m64':64}
class Id(int): pass # an address, Allocation or Domain; never a number of the program
class Hp: # the value of a HeapArray; only the elements that were written are kept
    def __init__(s,n,zero,mem=None): s.n,s.zero,s.mem,s.live=n,zero,{} if mem is None else mem,True
    def __getitem__(s,i):
        if i not in s.mem: s.mem[i]=s.zero()
        return s.mem[i]
    def __setitem__(s,i,v): s.mem[i]=v
PTRDIFF_MAX=2**63-1
SUCCEED=False # True: look only at the path where every allocation succeeds
DEAD=False # True: statements after a return are left out instead of being rejected (for mutate6.py)
KW={'let','return','match','if','else','loop','continue','break','fn'}
def lex(t):
    out=[];i=0;line=1;bol=0
    while i<len(t):
        m=TOK.match(t,i)
        if not m: raise Unsupported(f'char {t[i]!r}')
        if m[3]: out.append((m[3],(line,i-bol+1)))
        s=m[0]
        if '\n' in s: line+=s.count('\n'); bol=i+s.rfind('\n')+1
        i=m.end()
    out.append(('<eof>',(line,i-bol+1))); return out
# ---- parser: nodes are tuples (kind,pos,...)
class P:
    def __init__(s,t): s.t=lex(t); s.i=0; s.structs={}; s.sums={}; s.fns={}; s.bt={}; s.names={s.t[k+1][0] for k in range(len(s.t)-1) if s.t[k][0]=='struct'}|{'OneBacking'}
    def pk(s,k=0): return s.t[min(s.i+k,len(s.t)-1)][0]
    def pos(s): return s.t[s.i][1]
    def nx(s): s.i+=1; return s.t[s.i-1][0]
    def eat(s,x):
        if s.pk()!=x: raise Unsupported(f'expected {x} got {s.pk()} at {s.pos()}')
        s.i+=1
    def opt(s,x):
        if s.pk()==x: s.i+=1; return True
    def ident(s):
        x=s.nx()
        if not re.match(r'[A-Za-z_]\w*$',x) or x in KW: raise Unsupported(f'name {x} at {s.t[s.i-1][1]}')
        return x
    def ty(s):
        n=s.ident()
        if n in('ptr','Option','slot','Slot'):
            s.eat('<'); a=s.ty(); s.eat('>'); return ({'ptr':'ptr','Option':'opt'}.get(n,'slot'),a)
        if n in('ref','span'):
            s.eat('<'); m=s.ident(); s.eat(','); a=s.ty(); s.eat('>'); return (n,m,a)
        if n=='HeapArray': s.eat('<'); a=s.ty(); s.eat('>'); return ('heap',a)
        if n=='Array': s.eat('<'); a=s.ty(); s.eat(','); c=int(s.nx()); s.eat('>'); return ('arr',a,c)
        if n in s.names: return ('S',n)
        if n in INT or n in('bool','unit','Allocation','Storage','LifetimeDomain'): return n
        return ('E',n)
    def unit(s):
        while s.pk()!='<eof>':
            p=s.pos(); k=s.nx()
            if k=='struct':
                n=s.ident(); s.eat('{'); f=[]
                while s.pk()!='}':
                    a=s.ident(); s.eat(':'); f.append((a,s.ty()))
                    if not s.opt(','): break
                s.eat('}'); s.structs[n]=f
            elif k=='sum':
                n=s.ident(); s.eat('{'); f=[]
                while s.pk()!='}':
                    a=s.ident(); b=None
                    if s.opt('('): b=s.ty(); s.eat(')')
                    f.append((a,b))
                    if not s.opt(','): break
                s.eat('}'); s.sums[n]=f
            elif k=='fn':
                n=s.ident(); s.eat('('); f=[]
                while s.pk()!=')':
                    a=s.ident(); s.eat(':'); f.append((a,s.ty()))
                    if not s.opt(','): break
                s.eat(')'); s.eat('->'); r=s.ty(); s.fns[n]=(f,r,s.block(),p)
            else: raise Unsupported(f'item {k} at {p}')
        return s
    def block(s):
        p=s.pos(); s.eat('{'); items=[]; tail=None
        while s.pk()!='}':
            q=s.pos(); k=s.pk()
            if k=='let':
                s.nx()
                if s.pk()=='(': raise Unsupported('multi-result binding')
                n=s.ident()
                if s.pk()=='{':
                    s.nx(); f=[]
                    while s.pk()!='}':
                        a=s.ident(); f.append((a,s.ident() if s.opt(':') else a))
                        if not s.opt(','): break
                    s.eat('}'); s.eat('='); e=s.expr(); s.eat(';'); items.append(('destr',q,n,f,e))
                else: s.eat('='); e=s.expr(); s.eat(';'); items.append(('let',q,n,e))
            elif k in('return','break'): s.nx(); e=s.expr(); s.eat(';'); items.append((k,q,e))
            elif k=='continue': s.nx(); a=s.args(); s.eat(';'); items.append(('continue',q,a))
            else:
                e=s.expr()
                if s.opt(';'): items.append(('expr',q,e))
                else: tail=e; break
        end=s.pos(); s.eat('}'); return ('block',p,items,tail,end)
    def args(s):
        s.eat('('); a=[]
        while s.pk()!=')':
            a.append(s.expr())
            if not s.opt(','): break
        s.eat(')'); return a
    def expr(s):
        a=s.cmp(); o=s.pk()
        if o in('&&','||'):
            p=s.pos(); L=[a]
            while s.pk() in('&&','||'):
                if s.nx()!=o: raise Unsupported('mixed logic')
                L.append(s.cmp())
            return ('logic',p,o,L)
        return a
    def cmp(s):
        a=s.add()
        if s.pk() in('==','!=','<','<=','>','>='): p=s.pos(); o=s.nx(); return ('bin',p,o,a,s.add())
        return a
    def add(s):
        a=s.prim(); p=s.pos(); o=s.pk()
        if o in('<','>') and s.pk(1)==o and s.t[s.i+1][1]==(p[0],p[1]+1): s.i+=2; a=('bin',p,o+o,a,s.prim())
        elif o in('+','-','*','/','%'): s.nx(); a=('bin',p,o,a,s.prim())
        if s.pk() in('+','-','*','/','%'): raise Unsupported('two operators')
        return a
    def prim(s):
        p=s.pos(); k=s.pk()
        if k=='{': return s.block()
        if k=='if':
            s.nx(); s.eat('('); c=s.expr(); s.eat(')'); a=s.block(); s.eat('else'); return ('if',p,c,a,s.block())
        if k=='loop':
            s.nx(); s.eat('('); v=[]
            while s.pk()!=')':
                n=s.ident(); s.eat('='); v.append((n,s.expr()))
                if not s.opt(','): break
            s.eat(')'); return ('loop',p,v,s.block())
        if k=='match':
            s.nx(); e=s.expr(); s.eat('{'); arms=[]
            while s.pk()!='}':
                n=s.ident(); b=None
                if s.opt('('): b=s.ident(); s.eat(')')
                s.eat('='); s.eat('>'); arms.append((n,b,s.block())); s.opt(',')
            s.eat('}'); return ('match',p,e,arms)
        if k in('true','false'): s.nx(); return ('lit',p,'bool',k=='true')
        if k=='unit': s.nx(); return ('lit',p,'unit',None)
        if k=='Option':
            t=s.ty(); s.eat('::'); v=s.ident(); a=s.args() if s.pk()=='(' else None; return ('var',p,t,v,a)
        if k=='Array':
            t=s.ty(); s.eat('{'); a=[]
            while s.pk()!='}':
                a.append(s.expr())
                if not s.opt(','): break
            s.eat('}'); return ('arr',p,t,a)
        n=s.ident()
        if n in INT and s.pk()=='(' and s.pk(1).isdigit() and s.pk(2)==')': s.nx(); v=int(s.nx()); s.eat(')'); return ('lit',p,n,v)
        if n in INT and s.pk()=='(': return ('conv',p,n,s.args()[0])
        if n in('loan_read','loan_write','loan_exclusive_read'):
            s.eat('('); d=s.ident(); d=(d,s.ident()) if s.opt('@') else d; s.eat(')'); s.eat('{'); s.eat('|'); b=s.ident(); s.eat('|'); s.i-=1; s.t[s.i]=('{',s.pos()); return (n,p,d,b,s.block())
        if n in('loan_read_ptr',): raise Unsupported(n)
        if s.pk()=='::': s.nx(); v=s.ident(); a=s.args() if s.pk()=='(' else None; return ('var',p,('E',n),v,a)
        if n in('try_allocate_one','into_slot','erase_slot','try_heap_array'): s.eat('<'); t=s.ty(); s.eat('>'); return ('call',p,n,t,s.args())
        if s.pk()=='(': return ('call',p,n,None,s.args())
        if s.pk()=='{' and n in s.names:
            s.nx(); f=[]
            while s.pk()!='}':
                a=s.ident(); s.eat(':'); f.append((a,s.expr()))
                if not s.opt(','): break
            s.eat('}'); return ('new',p,n,f)
        if s.pk()=='@': s.nx(); return ('proj',p,n,s.ident())
        return ('id',p,n)
G=('S','OneBacking')
# ---- static pass
class Static:
    def __init__(s,u): s.u=u; s.st=dict(u.structs); s.st['OneBacking']=[('allocation','Allocation'),('raw','Storage')]
    def copy(s,t):
        if isinstance(t,str): return t not in('Allocation','Storage','LifetimeDomain')
        if t[0] in('ptr',): return True
        if t[0]=='ref': return t[1]!='exclusive'
        if t[0] in('opt','arr'): return s.copy(t[1])
        if t[0]=='span': return True
        if t[0] in('slot','heap'): return False
        if t[0]=='S':
            if t[1]=='OneBacking': return False
            return all(x==('opt',('ptr',t)) or s.copy(x) for _,x in s.st[t[1]])
        if t[0]=='E': return all(x is None or s.copy(x) for _,x in s.u.sums[t[1]])
        raise Unsupported(t)
    def owns(s,t): return isinstance(t,tuple) and (t[0]=='heap' or t[0]=='opt' and s.owns(t[1]) or t[0]=='S' and any(s.owns(x) for _,x in s.st[t[1]]))
    def hasref(s,t): return isinstance(t,tuple) and (t[0] in('ref','span') or (t[0]=='opt' and s.hasref(t[1])))
    def weak(s,t): return (t[0],'read',t[2]) if t[0] in('ref','span') and t[1]=='write' else ('opt',s.weak(t[1])) if t[0]=='opt' and s.hasref(t) else t
    def run(s):
        s.bad=[]
        for n,(ps,r,b,p) in s.u.fns.items():
            if s.hasref(r): raise Unsupported(f'result type of {n}')
            s.fn=n; s.n=0; s.loans={}; s.ret=r; s.loop=None; s.gone=frozenset()
            env={}
            for a,t in ps: env[a]=(t,s.new())
            try: t,g=s.block(b,[env],frozenset(),True,env)
            except Bad as x: s.bad.append((n,x)); continue # the first in source order is reported; the rest is still typed
            if g is not None and t!=r: raise Unsupported(f'result type {n}: {t} vs {r} at {b[1]}')
    def new(s): s.n+=1; return s.n
    def look(s,env,n,p):
        for e in reversed(env):
            if n in e: return e[n]
        raise Unsupported(f'unknown name {n} at {p}')
    def leak(s,e,g,p):
        for n,(t,i) in e.items():
            if not s.copy(t) and i not in g: raise Bad('leak',p,n)
    def block(s,b,env,g,ctl,own=None):
        e={} ; env=env+[e]; t='unit'
        def let(n,t,p):
            if n in e: raise Unsupported(f'duplicate {n} at {p}')
            e[n]=(t,s.new())
        for it in b[2]:
            k,p=it[0],it[1]
            if g is None:
                if DEAD: break
                raise Unsupported(f'unreachable at {p}')
            if k=='let':
                t,g=s.ex(it[3],env,g,ctl)
                if g is not None: let(it[2],t,p)
            elif k=='destr':
                t,g=s.ex(it[4],env,g,ctl)
                if t!=('S',it[2]) or sorted(a for a,_ in s.st[it[2]])!=sorted(a for a,_ in it[3]): raise Unsupported(f'pattern at {p}')
                for a,b_ in it[3]: let(b_,dict(s.st[it[2]])[a],p)
            elif k=='expr':
                t,g=s.ex(it[2],env,g,ctl)
                if g is not None and not s.copy(t): raise Bad('discard',p)
            elif k=='return':
                if not ctl: raise Unsupported(f'return in loan at {p}')
                t,g=s.ex(it[2],env,g,ctl)
                if t!=s.ret: raise Unsupported(f'return type at {p}')
                for q in env: s.leak(q,g,p)
                g=None
            elif k=='break':
                if not s.loop: raise Unsupported('break')
                t,g=s.ex(it[2],env,g,ctl); L=s.loop
                for q in env[L['depth']:]: s.leak(q,g,p)
                L['out'].append((t,frozenset(x for x in g if x<=L['mark']),p)); g=None
            elif k=='continue':
                if not s.loop: raise Unsupported('continue')
                L=s.loop; ts=[]
                for a in it[2]: t,g=s.ex(a,env,g,ctl); ts.append(t)
                if ts!=L['types']: raise Unsupported(f'continue types at {p}')
                for q in env[L['depth']:]: s.leak(q,g,p)
                if frozenset(x for x in g if x<=L['mark'])!=L['in']: raise Bad('loop-capture',p)
                g=None
            t='unit'
        if g is None: return None,None
        if b[3] is not None: t,g=s.ex(b[3],env,g,ctl)
        if g is None: return None,None
        s.leak(e,g,b[4])
        if own is not None: s.leak(own,g,b[4])
        return t,g
    def use(s,env,n,g,p):
        t,i=s.look(env,n,p)
        if i in g: raise Bad('use-after-move',p,n)
        if s.copy(t):
            if s.loans.get(i)=='x': raise Bad('loan-conflict',p,n)
            return t,g
        if i in s.loans: raise Bad('loan-conflict',p,n)
        return t,g|{i}
    def join(s,rs,p,mark):
        rs=[(t,frozenset(x for x in g if x<=mark)) for t,g in rs if g is not None]
        if not rs: return None,None
        if len({t for t,_ in rs})>1: raise Unsupported(f'arm types at {p}: {[t for t,_ in rs]}')
        if len({g for _,g in rs})>1: raise Bad('join',p)
        return rs[0]
    def ex(s,e,env,g,ctl):
        k,p=e[0],e[1]
        if k=='lit':
            if e[2] in INT and e[3]>=1<<INT[e[2]]: raise Unsupported('literal')
            return e[2],g
        if k=='id': return s.use(env,e[2],g,p)
        if k=='block': return s.block(e,env,g,ctl)
        if k=='bin':
            a,g=s.ex(e[3],env,g,ctl); b,g=s.ex(e[4],env,g,ctl)
            o=e[2]; s.u.bt[p]=a
            if o in('<<','>>'):
                if b!='usize' or a not in INT or a[0]!='u' or a=='usize': raise Unsupported(f'shift at {p}')
                return a,g
            if a!=b or a not in INT: raise Unsupported(f'operands at {p}: {a} {b}')
            if a[0]=='m' and o not in('+','-','*','==','!='): raise Unsupported(f'modular {o}')
            return (a if o in('+','-','*','/','%') else 'bool'),g
        if k=='logic':
            for x in e[3]:
                g0=g; t,g=s.ex(x,env,g,ctl)
                if t!='bool' or g!=g0: raise Unsupported(f'logic at {p}')
            return 'bool',g
        if k=='conv':
            t,g=s.ex(e[3],env,g,ctl)
            if t not in INT or (t[0]=='m' and e[2]!=t): raise Unsupported(f'conversion at {p}')
            return e[2],g
        if k=='arr':
            for x in e[3]:
                t,g=s.ex(x,env,g,ctl)
                if t!=e[2][1]: raise Unsupported(f'element type at {p}')
            if len(e[3])!=e[2][2]: raise Unsupported(f'element count at {p}')
            return e[2],g
        if k=='if':
            t,g=s.ex(e[2],env,g,ctl)
            if t!='bool': raise Unsupported('condition')
            m=s.n; return s.join([s.block(e[3],env,g,ctl),s.block(e[4],env,g,ctl)],p,m)
        if k=='match':
            t,g=s.ex(e[2],env,g,ctl)
            vs={'None':None,'Some':t[1]} if t[0]=='opt' else dict(s.u.sums[t[1]]) if t[0]=='E' else None
            if vs is None or sorted(vs)!=sorted(a for a,_,_ in e[3]): raise Unsupported(f'match at {p}')
            m=s.n; rs=[]
            for v,b,bl in e[3]:
                if (b is None)!=(vs[v] is None): raise Unsupported('arm')
                if b=='_': raise Unsupported('wildcard')
                x={b:(vs[v],s.new())} if b else {}
                rs.append(s.block(bl,env+[x],g,ctl,x))
            return s.join(rs,p,m)
        if k=='loop':
            x={};ts=[]
            for n,i in e[2]: t,g=s.ex(i,env,g,ctl); ts.append(t); x[n]=t
            m=s.n; old=s.loop; L=s.loop={'types':ts,'in':g,'mark':m,'out':[],'depth':len(env)}
            if old: raise Unsupported('nested loop')
            x={n:(t,s.new()) for n,t in x.items()}
            t,g2=s.block(e[3],env+[x],g,ctl,None); s.loop=old
            if g2 is not None: raise Unsupported('loop falls through')
            return s.join([(t,g) for t,g,_ in L['out']],p,m)
        if k in('loan_read','loan_write','loan_exclusive_read'):
            d,fl=e[2] if type(e[2]) is tuple else (e[2],None)
            t,i=s.look(env,d,p)
            if i in g: raise Bad('use-after-move',p,d)
            if fl:
                if t[0]!='S' or not(s.copy(t) or s.owns(t)): raise Unsupported(f'designator at {p}')
                t=dict(s.st[t[1]])[fl]
            ex=k=='loan_exclusive_read'; had=s.loans.get(i)
            if had and (ex or had=='x'): raise Bad('loan-conflict',p,e[2])
            if t!='LifetimeDomain' if k=='loan_exclusive_read' else not(t=='LifetimeDomain' and k=='loan_read' or s.copy(t) and not s.hasref(t) and t!='unit' or t[0]=='heap' or t[0]=='S' and s.owns(t)): raise Unsupported('loan of '+str(t))
            s.loans[i]='x' if ex else 'r'; lp=s.loop; s.loop=None
            x={e[3]:(('ref','write' if k=='loan_write' else 'exclusive' if ex else 'read',t),s.new())}
            r,g=s.block(e[4],env+[x],g,False); s.loop=lp
            if had: s.loans[i]=had
            else: del s.loans[i]
            if s.hasref(r): raise Bad('ref-escape',p)
            return r,g
        if k=='var':
            t=e[2]; vs={'None':None,'Some':t[1]} if t[0]=='opt' else dict(s.u.sums[t[1]])
            if (vs[e[3]] is None)!=(e[4] is None): raise Unsupported('variant')
            if e[4] is not None:
                a,g=s.ex(e[4][0],env,g,ctl)
                if a!=vs[e[3]]: raise Unsupported(f'payload type at {p}: {a} {vs[e[3]]}')
            return t,g
        if k=='new':
            d=dict(s.st[e[2]])
            if sorted(d)!=sorted(a for a,_ in e[3]): raise Unsupported('labels')
            for a,x in e[3]:
                t,g=s.ex(x,env,g,ctl)
                if t!=d[a]: raise Unsupported(f'field type at {p}')
            return ('S',e[2]),g
        if k=='proj':
            t,i=s.look(env,e[2],p)
            if t[0]=='ref' and t[2][0]=='S': return ('ref',t[1],dict(s.st[t[2][1]])[e[3]]),g
            if t[0]=='S':
                if i in g: raise Bad('use-after-move',p,e[2])
                x=dict(s.st[t[1]])[e[3]]
                if s.copy(x) : return x,g
            raise Unsupported(f'projection at {p}')
        if k=='call': return s.call(e,env,g,ctl)
        raise Unsupported(k)
    def call(s,e,env,g,ctl):
        _,p,n,T,args=e; ts=[]
        if n=='ref_from_ptr':
            m=args[0][2]; q,g=s.ex(args[1],env,g,ctl); d,g=s.ex(args[2],env,g,ctl)
            if q[0]!='ptr' or d!=('ref','read','LifetimeDomain'): raise Unsupported(f'ref_from_ptr at {p}')
            return ('ref',m,q[1]),g
        for a in args:
            if n=='destroy' and a[0]=='id' and a is args[1]:
                t,i=s.look(env,a[2],p)
            else: t,g=s.ex(a,env,g,ctl)
            ts.append(t)
        def need(*w):
            if tuple(ts)!=w: raise Unsupported(f'arguments of {n} at {p}: {ts}')
        if n=='array_span':
            if ts[0][0]!='ref' or ts[0][2][0] not in('arr','heap'): raise Unsupported(f'array_span at {p}')
            return ('span',ts[0][1],ts[0][2][1]),g
        if n in('len','element','subspan'):
            if ts[0][0]!='span' or ts[1:]!=['usize']*{'len':0,'element':1,'subspan':2}[n]: raise Unsupported(f'{n} at {p}')
            return {'len':'usize','element':('ref',)+ts[0][1:],'subspan':ts[0]}[n],g
        if n=='try_allocate_one': need(); return ('opt',G),g
        if n=='try_heap_array': need('usize'); return ('opt',('heap',T)),g
        if n=='release_heap':
            if ts[0][0]!='heap': raise Unsupported(f'release_heap at {p}')
            need(ts[0]); return 'unit',g
        if n=='into_slot': need('Storage'); return ('slot',T),g
        if n=='erase_slot': need(('slot',T)); return 'Storage',g
        if n=='lifetime_domain': need(); return 'LifetimeDomain',g
        if n=='finalize_domain': need('LifetimeDomain'); return 'unit',g
        if n=='deallocate': need('Allocation','Storage'); return 'unit',g
        if n=='assert': need('bool'); return 'unit',g
        if n=='initialize':
            if ts[0]!=('slot',ts[1]) or ts[2]!=('ref','read','LifetimeDomain'): raise Unsupported(f'initialize at {p}')
            return ('ptr',ts[1]),g
        if n=='destroy':
            if ts[0][0]!='ptr' or ts[1]!=('ref','exclusive','LifetimeDomain'): raise Unsupported(f'destroy at {p}')
            return ('slot',ts[0][1]),g
        if n=='read':
            if ts[0][0]!='ref' or not s.copy(ts[0][2]): raise Unsupported(f'read at {p}')
            return ts[0][2],g
        if n in('replace','store'):
            if ts[0][0]=='ref' and s.owns(ts[0][2]): raise Bad('no-replace',p)
            if ts[0]==('ref','read',ts[1]): raise Bad('read-only',p)
            if ts[0]!=('ref','write',ts[1]): raise Unsupported(f'{n} at {p}: {ts}')
            return (ts[1] if n=='replace' else 'unit'),g
        if n in s.u.fns:
            f,r,_,_=s.u.fns[n]
            for i,(_,t) in enumerate(f):
                if i<len(ts) and t!=ts[i] and s.weak(t)==s.weak(ts[i]):
                    if s.weak(ts[i])!=t: raise Bad('read-only',p,n)
                    ts[i]=t
            need(*[t for _,t in f]); return r,g
        raise Unsupported(f'call {n} at {p}')
# ---- dynamic pass
def cp(v): # a moved or merged HeapArray gets its own cells, so that no path sees the writes of another
    if type(v) is Hp: z=Hp(v.n,v.zero,{i:cp(x) for i,x in v.mem.items()}); z.live=v.live; return z
    if type(v) is dict: return {a:cp(b) for a,b in v.items()}
    if type(v) is tuple and len(v)==2 and v[0]=='Some': return (v[0],cp(v[1]))
    return [cp(x) for x in v] if type(v) is list else v # arrays are values; a product is never changed in place
class Ret(Exception): pass
class Brk(Exception): pass
class Cont(Exception): pass
class Run:
    def __init__(s,u,pre,sites): s.u=u; s.pre=pre; s.used=[]; s.roots={}; s.dead=set(); s.stack=[]; s.n=0; s.steps=0; s.sites=sites; s.fnst=dict(u.structs); s.fnst['OneBacking']=[('allocation',0),('raw',0)]
    def new(s): s.n+=1; return Id(s.n)
    def size(s,t): # size and alignment on a 64-bit target
        if t=='bool' or t in INT: w=INT.get(t,8)//8; return w,w
        if t[0]=='arr': w,a=s.size(t[1]); return w*t[2],a
        o=0; m=1
        for _,x in s.fnst[t[1]]: w,a=s.size(x); o=-(-o//a)*a+w; m=max(m,a)
        return -(-o//m)*m,m
    def zero(s,t): return False if t=='bool' else 0 if t in INT else [s.zero(t[1]) for _ in range(t[2])] if t[0]=='arr' else {a:s.zero(x) for a,x in s.fnst[t[1]]}
    def err(s,kind,p,msg=''): raise Bad(kind,p,msg)
    def fn(s,n,args,p):
        s.stack.append((n,p)); f,_,b,_=s.u.fns[n]
        try: v=s.block(b,[dict(zip([a for a,_ in f],args))])
        except Ret as r: v=r.args[0]
        s.stack.pop(); return v
    def look(s,env,n):
        for e in reversed(env):
            if n in e: return e[n]
    def block(s,b,env):
        e={}; env=env+[e]; s.sites.add(b[1])
        for it in b[2]:
            k=it[0]
            if k=='let':
                e[it[2]]=s.ex(it[3],env)
                if s.u.watch is not None and it[2] in s.u.watch and not isinstance(e[it[2]],(tuple,list,dict,Hp)): s.u.watch[it[2]].add(e[it[2]])
            elif k=='destr': z=s.ex(it[4],env); e.update({b:z[a] for a,b in it[3]})
            elif k=='expr': s.ex(it[2],env)
            elif k=='return': raise Ret(s.ex(it[2],env))
            elif k=='break': raise Brk(s.ex(it[2],env))
            elif k=='continue': raise Cont([s.ex(a,env) for a in it[2]])
        return s.ex(b[3],env) if b[3] is not None else None
    def alive(s,i,d,p):
        r=s.roots[i]
        if not r['live']: s.err('stale',p)
        if r['dom']!=d: s.err('domain',p)
        return r
    def ex(s,e,env):
        k,p=e[0],e[1]; s.steps+=1
        if s.steps>200000: raise Unsupported('steps')
        if k=='lit': return e[3]
        if k=='id': v=s.look(env,e[2]); return cp(v)
        if k=='logic':
            for x in e[3]:
                if s.ex(x,env)!=(e[2]=='&&'): return e[2]=='||'
            return e[2]=='&&'
        if k=='conv':
            v=s.ex(e[3],env)
            if v>>INT[e[2]]: s.err('narrow',p)
            return v
        if k=='arr': return [s.ex(x,env) for x in e[3]]
        if k=='block': return s.block(e,env)
        if k=='bin':
            a=s.ex(e[3],env); b=s.ex(e[4],env); o=e[2]
            if o in('+','-','*','/','%','<<','>>'):
                T=s.u.bt.get(p,'?'); w=INT.get(T,200) # untyped only after a static error in the same function
                if o in('/','%'):
                    if b==0: s.err('divzero',p)
                    return a//b if o=='/' else a%b
                if o in('<<','>>'):
                    if b>=w: s.err('shift',p)
                    return (a<<b)%(1<<w) if o=='<<' else a>>b
                v=a+b if o=='+' else a-b if o=='-' else a*b
                if T[0]=='m': return v%(1<<w)
                if v<0 or v>>w: s.err('overflow',p)
                return v
            return {'==':a==b,'!=':a!=b,'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b}[o]
        if k=='if': return s.block(e[3] if s.ex(e[2],env) else e[4],env)
        if k=='match':
            v=s.ex(e[2],env); n,x=('None',None) if v is None else v
            for a,b,bl in e[3]:
                if a==n: return s.block(bl,env+[{b:x} if b else {}])
        if k=='loop':
            v=[s.ex(i,env) for _,i in e[2]]
            while True:
                try: s.block(e[3],env+[dict(zip([n for n,_ in e[2]],v))])
                except Brk as b: return b.args[0]
                except Cont as c: v=c.args[0]
        if k in('loan_read','loan_write','loan_exclusive_read'):
            d,fl=e[2] if type(e[2]) is tuple else (e[2],None)
            v=s.look(env,d)
            if fl:
                c=[v[fl]]; x=s.block(e[4],env+[{e[3]:('ref',c,0)}])
                if k=='loan_write': z=next(z for z in reversed(env) if d in z); z[d]={**z[d],fl:c[0]}
                return x
            if type(v) is list: return s.block(e[4],env+[{e[3]:('ref',v,None)}])
            if type(v) is Id: return s.block(e[4],env+[{e[3]:v}])
            c=[v]; x=s.block(e[4],env+[{e[3]:('ref',c,0)}]) # a Copy local is lent as a cell and written back
            if k=='loan_write': next(z for z in reversed(env) if e[2] in z)[e[2]]=c[0]
            return x
        if k=='var':
            if e[4] is not None: return (e[3],s.ex(e[4][0],env))
            return None if e[3]=='None' and e[2][0]=='opt' else (e[3],None)
        if k=='new': return {a:s.ex(x,env) for a,x in e[3]}
        if k=='proj':
            v=s.look(env,e[2])
            if isinstance(v,tuple) and v[0]=='ref': return ('ref',v[1],(v[2],e[3]) if type(v[1]) in(list,Hp) else e[3])
            return v[e[3]]
        _,p,n,T,args=e
        if n=='ref_from_ptr':
            i=s.ex(args[1],env); d=s.ex(args[2],env); s.alive(i,d,p); return ('ref',i,None)
        a=[s.ex(x,env) for x in args]
        if n=='array_span':
            _,i,f=a[0]
            h=i[f[0]][f[1]] if type(f) is tuple else i[f] if f is not None and type(i) is list else None
            if type(h) is Hp: return ('span',h,0,h.n)
            if type(i) is not list or type(f) is tuple: raise Unsupported('array inside another object')
            if f is not None: i=i[f] # a row; rows are overwritten in place, so this name stays right
            return ('span',i,0,len(i))
        if n=='len': return a[0][3]
        if n=='element':
            if a[1]>=a[0][3]: s.err('bounds',p)
            return ('ref',a[0][1],a[0][2]+a[1])
        if n=='subspan':
            if a[1]>a[0][3] or a[2]>a[0][3]-a[1]: s.err('bounds',p)
            return ('span',a[0][1],a[0][2]+a[1],a[2])
        if n=='try_allocate_one':
            j=len(s.used); c=s.pre[j] if j<len(s.pre) else True; s.used.append(c)
            if not c: return None
            i=s.new(); return ('Some',{'allocation':i,'raw':i})
        if n=='try_heap_array':
            if a[0]*s.size(T)[0]>PTRDIFF_MAX: return None # refused before the allocation
            if a[0]:
                j=len(s.used); c=s.pre[j] if j<len(s.pre) else True; s.used.append(c)
                if not c: return None
            return ('Some',Hp(a[0],lambda:s.zero(T)))
        if n=='release_heap':
            if not a[0].live: s.err('use-after-move',p)
            a[0].live=False; return None
        if n in('into_slot','erase_slot'): return a[0]
        if n=='lifetime_domain': return s.new()
        if n=='finalize_domain':
            if any(r['live'] and r['dom']==a[0] for r in s.roots.values()): s.err('live-root',p)
            s.dead.add(a[0]); return None
        if n=='deallocate':
            if a[0]!=a[1]: s.err('pair',p)
            return None
        if n=='assert':
            if not a[0]: s.err('assert',p)
            return None
        if n=='initialize': i=s.new(); s.roots[i]={'live':True,'dom':a[2],'val':a[1],'mem':a[0]}; return i
        if n=='destroy': r=s.alive(a[0],a[1],p); r['live']=False; return r['mem']
        if n in('read','replace','store'):
            _,i,f=a[0]
            if type(i) is Hp and not i.live: s.err('stale',p)
            if type(i) in(list,Hp):
                if type(f) is tuple:
                    old=i[f[0]][f[1]]
                    if n!='read': i[f[0]]={**i[f[0]],f[1]:a[1]}
                    return old if n!='store' else None
                old=cp(i if f is None else i[f])
                if n!='read':
                    if f is None: i[:]=cp(a[1])
                    elif type(i[f]) is list: i[f][:]=cp(a[1])
                    else: i[f]=a[1]
                return old if n!='store' else None
            r=s.roots[i]
            if not r['live']: s.err('stale',p)
            old=r['val'] if f is None else r['val'][f]
            if n=='read': return old
            r['val']=a[1] if f is None else {**r['val'],f:a[1]}
            return old if n=='replace' else None
        return s.fn(n,a,p)
def chain(u,a,b,seen=()):
    """positions of the calls that lead from function a to function b (first way in source order)"""
    if a==b: return []
    L=[]
    def walk(x):
        if isinstance(x,tuple) and x and x[0]=='call' and x[2] in u.fns: L.append((x[1],x[2]))
        if isinstance(x,(tuple,list)):
            for y in x: walk(y)
    walk(u.fns[a][2])
    for p,n in sorted(L):
        if n not in seen:
            c=chain(u,n,b,seen+(n,))
            if c is not None: return [list(p)]+c
def names(x,out=None):
    out=set() if out is None else out
    if isinstance(x,str): out.add(x)
    elif isinstance(x,(tuple,list)):
        for y in x: names(y,out)
    return out
def canon(env,r):
    """the state that the rest of main can see, without the numbers given to addresses, Allocations and Domains"""
    m={}; out=[]; q=[]
    def v(x):
        if type(x) is Id:
            if x in r.roots and not r.roots[x]['live']: return 'ended'
            if x not in m: m[x]=len(m); q.append(x)
            return ('#',m[x])
        if type(x) is Hp: return ('heap',x.n,x.live,tuple((i,v(y)) for i,y in sorted(x.mem.items()) if y!=x.zero()))
        if isinstance(x,dict): return tuple((a,v(b)) for a,b in sorted(x.items()))
        if isinstance(x,(tuple,list)): return tuple(v(y) for y in x)
        return x
    out=[(a,v(env[a])) for a in sorted(env)]
    while q:
        x=q.pop(0)
        if x in r.roots: z=r.roots[x]; out.append((m[x],v(z['dom']),v(z['mem']),v(z['val'])))
        elif x in r.dead: out.append((m[x],'dead'))
        else: out+=[(m[x],v(i)) for i in sorted(r.roots) if r.roots[i]['live'] and r.roots[i]['dom']==x]
    return repr(out)
def judge(text,cap=200000,entry='main',watch=None):
    """watch: a dict name -> set, filled with the numbers a let of that name takes on any path"""
    u=P(text).unit(); u.watch=watch
    st=[]
    Static_=Static(u); Static_.run()
    for f,b in Static_.bad: st.append({'kind':b.kind,'line':b.pos[0],'col':b.pos[1],'fn':f,'calls':[],'phase':'static','what':b.msg,'paths':0})
    errs={}; sites=set(); body=u.fns[entry][2]; items=body[2]+([('expr',body[1],body[3])] if body[3] is not None else [])
    after=[set()]
    for it in reversed(items): after.append(after[-1]|names(it))
    after=after[::-1][1:] # names used after statement k
    sites.add(body[1]); states={0:(1,{},{},set(),0)}; n=0; done=0; top=1
    for k,it in enumerate(items):
        nxt={}
        for mult,env0,roots0,dead0,n0 in states.values():
            todo=[[]]
            while todo:
                pre=todo.pop(); n+=1
                if n>cap or len(nxt)>cap: return {'verdict':'cap','errors':[],'paths':n}
                r=Run(u,pre,sites); r.stack.append((entry,(0,0))); r.n=n0; r.dead=set(dead0); r.roots={a:dict(b) for a,b in roots0.items()}; env={a:cp(b) for a,b in env0.items()}
                try:
                    if it[0]=='let':
                        env[it[2]]=r.ex(it[3],[env])
                        if u.watch is not None and it[2] in u.watch: u.watch[it[2]].add(env[it[2]])
                    elif it[0]=='destr': z=r.ex(it[4],[env]); env.update({b_:z[a_] for a_,b_ in it[3]})
                    elif it[0]=='return': r.ex(it[2],[env]); done+=mult
                    else: r.ex(it[2],[env])
                    if it[0]!='return':
                        env={a:b for a,b in env.items() if a in after[k]}; key=canon(env,r)
                        if key in nxt: nxt[key]=(nxt[key][0]+mult,)+nxt[key][1:]
                        else: nxt[key]=(mult,env,r.roots,r.dead,r.n)
                except Ret: done+=mult
                except Bad as b:
                    done+=mult
                    if b.kind!='assert' or not st: q=(b.kind,b.pos,tuple(r.stack[1:])); errs[q]=errs.get(q,0)+mult
                except (TypeError,KeyError):
                    if not st: raise
                    done+=mult
                for i in range(len(pre),0 if SUCCEED else len(r.used)): todo.append(r.used[:i]+[False])
        states=nxt; top=max(top,len(nxt))
    runs=n; n=done+sum(z[0] for z in states.values())
    al=set()
    def walk(x):
        if isinstance(x,tuple) and x and x[0]=='if': al.add(x[3][1]); al.add(x[4][1])
        if isinstance(x,(tuple,list)):
            for y in x: walk(y)
    for f in u.fns.values(): walk(f[2])
    E=[{'kind':k,'line':p[0],'col':p[1],'fn':ch[-1][0] if ch else entry,'calls':[list(q) for _,q in ch],'phase':'dynamic','paths':c} for (k,p,ch),c in errs.items()]
    for e in st: e['calls']=chain(u,entry,e['fn']) or []
    E=sorted(E+st,key=lambda e:e['calls']+[[e['line'],e['col']]]) # order in which main reaches them: call positions first
    return {'verdict':'unsafe' if E else 'safe','errors':E,'paths':n,'runs':runs,'states':top,'unrun_if_arms':len(al-sites)}
if __name__=='__main__':
    for f in sys.argv[1:]:
        try: r=judge(open(f).read())
        except Unsupported as x: r={'verdict':'unsupported','why':str(x)}
        print(f,json.dumps(r,ensure_ascii=False))
