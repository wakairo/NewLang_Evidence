"""Track R's own reader of the spec: a small type/ownership checker and interpreter for the Pank subset
used by the originals.  Written only from the spec; it does not contain or call the compiler."""
import sys,re
INTS={}
for b in (8,16,32,64):
    INTS['i%d'%b]=(-2**(b-1),2**(b-1)-1); INTS['u%d'%b]=(0,2**b-1); INTS['m%d'%b]=(0,2**b-1)
INTS['usize']=(0,2**64-1)
RES={'fn','let','return','match','if','else','loop','continue','break','unit','true','false','byte'}|set(INTS)
CORE={'len','element','subspan','read','store','replace','swap','array_span','release_heap','copy_elements','assert','loan_read','loan_write','try_heap_array'}
TOK=re.compile(r'\s+|(?P<w>[A-Za-z_]\w*)|(?P<n>\d+)|(?P<p>->|=>|::|<=|>=|==|!=|&&|\|\||<<|[-+*/%<>=!{}(),;:|@])')
class Err(Exception): pass
def lex(s):
    out=[];i=0;line=1
    while i<len(s):
        m=TOK.match(s,i)
        if not m: raise Err(f'line {line}: bad char {s[i]!r}')
        if m.lastgroup: out.append((m.lastgroup,m.group(),line))
        line+=m.group().count('\n'); i=m.end()
    out.append(('e','<eof>',line)); return out
U=('unit',);B=('bool',);Z=('usize',)
class P:
    def __init__(s,src): s.t=lex(src); s.i=0
    def pk(s,k=0): return s.t[min(s.i+k,len(s.t)-1)][1]
    def ln(s): return s.t[s.i][2]
    def nx(s): s.i+=1; return s.t[s.i-1][1]
    def ex(s,v):
        if s.pk()!=v: raise Err(f'line {s.ln()}: expected {v!r}, got {s.pk()!r}')
        return s.nx()
    def name(s):
        if s.t[s.i][0]!='w': raise Err(f'line {s.ln()}: name expected, got {s.pk()!r}')
        return s.nx()
    def ty(s):
        n=s.name(); a=[]
        if s.pk()=='<':
            s.nx()
            while 1:
                a.append(int(s.nx()) if s.t[s.i][0]=='n' else s.ty())
                if s.pk()==',': s.nx(); continue
                s.ex('>'); break
        if n in('ref','span'): a[0]=a[0][0]
        return (n,*a)
    def unit(s):
        fns={};st={};su={}
        while s.pk()!='<eof>':
            l=s.ln();k=s.nx();n=s.name()
            if n in fns or n in st or n in su: raise Err(f'line {l}: dup {n}')
            if k=='fn':
                s.ex('(');ps=[]
                while s.pk()!=')':
                    p=s.name();s.ex(':');ps.append((p,s.ty()))
                    if s.pk()==',':
                        s.nx()
                        if s.pk()==')': raise Err(f'line {l}: trailing comma')
                s.ex(')');s.ex('->');r=s.ty();fns[n]=(ps,r,s.block(),l)
            elif k=='struct':
                s.ex('{');f={}
                while s.pk()!='}':
                    p=s.name();s.ex(':');f[p]=s.ty()
                    if s.pk()==',': s.nx()
                s.ex('}');st[n]=f
            elif k=='sum':
                s.ex('{');f={}
                while s.pk()!='}':
                    p=s.name();f[p]=None
                    if s.pk()=='(': s.nx();f[p]=s.ty();s.ex(')')
                    if s.pk()==',': s.nx()
                s.ex('}');su[n]=f
            else: raise Err(f'line {l}: item {k}')
        return fns,st,su
    def block(s):
        l=s.ln();s.ex('{');it=[];tail=None
        while s.pk()!='}':
            l2=s.ln();k=s.pk()
            if tail is not None: raise Err(f'line {l2}: missing ; before {k!r}')
            if k=='let':
                s.nx();n=s.name()
                if s.pk()=='{':
                    s.nx();fs=[]
                    while s.pk()!='}':
                        f=s.name();b=f
                        if s.pk()==':': s.nx();b=s.name()
                        fs.append((f,b))
                        if s.pk()==',': s.nx()
                    s.ex('}');s.ex('=');it.append(['des',l2,n,fs,s.expr()])
                else: s.ex('=');it.append(['let',l2,n,s.expr()])
                s.ex(';')
            elif k=='return': s.nx();it.append(['ret',l2,s.expr()]);s.ex(';')
            elif k=='break': s.nx();it.append(['brk',l2,s.expr()]);s.ex(';')
            elif k=='continue':
                s.nx();it.append(['cont',l2,s.args()]);s.ex(';')
            else:
                e=s.expr()
                if s.pk()==';': s.nx();it.append(['ex',l2,e])
                else: tail=e
        s.ex('}');return ['block',l,it,tail]
    def args(s):
        s.ex('(');a=[]
        while s.pk()!=')':
            a.append(s.expr())
            if s.pk()==',':
                s.nx()
                if s.pk()==')': raise Err(f'line {s.ln()}: trailing comma')
        s.ex(')');return a
    def expr(s): return s.bin(0)
    LV=[['||'],['&&'],['==','!=','<','<=','>','>='],['<<','>>'],['+','-'],['*','/','%']]
    def op(s):
        if s.pk()=='>' and s.pk(1)=='>' : return '>>'
        return s.pk()
    def bin(s,v):
        if v==6: return s.un()
        a=s.bin(v+1);n=0
        while s.op() in s.LV[v]:
            l=s.ln();o=s.op();s.nx()
            if o=='>>': s.nx()
            if v in(2,3) and n: raise Err(f'line {l}: chained {o}')
            n+=1;a=['bin',l,o,a,s.bin(v+1)]
        return a
    def un(s):
        if s.pk()=='!': l=s.ln();s.nx();return ['not',l,s.un()]
        e=s.prim()
        if s.pk()=='@':
            l=s.ln();s.nx()
            if e[0]!='var': raise Err(f'line {l}: @ needs a name')
            e=['fld',l,e,s.name()]
            if s.pk()=='@': raise Err(f'line {l}: chained @')
        return e
    def prim(s):
        l=s.ln();k=s.pk()
        if k=='{': return s.block()
        if k=='if':
            s.nx();s.ex('(');c=s.expr();s.ex(')');a=s.block();s.ex('else');return ['if',l,c,a,s.block()]
        if k=='match':
            s.nx();e=s.expr();s.ex('{');arms=[]
            while s.pk()!='}':
                v=s.name();b=None
                if s.pk()=='(': s.nx();b=s.name();s.ex(')')
                s.ex('=>');arms.append((v,b,s.block()))
                if s.pk()!='}': s.ex(',')
            s.ex('}');return ['match',l,e,arms]
        if k=='loop':
            s.nx();s.ex('(');ps=[]
            while s.pk()!=')':
                n=s.name();s.ex('=');ps.append((n,s.expr()))
                if s.pk()==',': s.nx()
            s.ex(')');return ['loop',l,ps,s.block()]
        if k in('loan_read','loan_write'):
            s.nx();s.ex('(');n=s.name();f=None
            if s.pk()=='@': s.nx();f=s.name()
            s.ex(')');s.ex('{');s.ex('|');b=s.name();s.ex('|');s.i-=1
            s.t[s.i]=('p','{',l);return ['loan',l,k[5:],n,f,b,s.block()]
        if k in('true','false'): s.nx();return ['lit',l,B,k=='true']
        if k=='unit': s.nx();return ['lit',l,U,None]
        if k in INTS or k=='byte':
            s.nx();s.ex('(')
            neg=s.pk()=='-'
            if neg: s.nx()
            if s.t[s.i][0]=='n':
                v=int(s.nx())*(-1 if neg else 1);s.ex(')')
                if k=='byte' or not INTS[k][0]<=v<=INTS[k][1]: raise Err(f'line {l}: literal {k}({v})')
                return ['lit',l,(k,),v]
            e=s.expr();s.ex(')');return ['conv',l,(k,),e]
        if k=='try_heap_array': s.nx();s.ex('<');t=s.ty();s.ex('>');return ['heap',l,t,s.args()]
        if s.t[s.i][0]!='w': raise Err(f'line {l}: unexpected {k!r}')
        if k[0].isupper():
            t=s.ty()
            if s.pk()=='::':
                s.nx();v=s.name();e=None
                if s.pk()=='(':
                    a=s.args()
                    if len(a)!=1: raise Err(f'line {l}: ctor arity')
                    e=a[0]
                return ['ctor',l,t,v,e]
            s.ex('{');fs=[]
            if t[0]=='Array':
                while s.pk()!='}':
                    fs.append(s.expr())
                    if s.pk()!='}': s.ex(',')
                s.ex('}');return ['arr',l,t,fs]
            while s.pk()!='}':
                f=s.name();s.ex(':');fs.append((f,s.expr()))
                if s.pk()!='}': s.ex(',')
            s.ex('}');return ['mk',l,t,fs]
        s.nx()
        if s.pk()=='(': return ['call',l,k,s.args()]
        return ['var',l,k]
def show(t): return t[0]+('<'+','.join(x if isinstance(x,str) else str(x) if isinstance(x,int) else show(x) for x in t[1:])+'>' if len(t)>1 else '')
NV=('never',)
class C:
    def __init__(s,fns,st,su):
        s.f,s.s,s.u=fns,st,su;s.errs=[];s.used=set()
        for n,(ps,r,b,l) in fns.items():
            try: s.fn(n,ps,r,b,l)
            except Err as e: s.errs.append(f'{n}: {e}')
    def owns(s,t):
        if t[0]=='HeapArray': return True
        if t[0] in s.s: return any(s.owns(x) for x in s.s[t[0]].values())
        if t[0] in s.u: return any(x and s.owns(x) for x in s.u[t[0]].values())
        if t[0] in('Option','Result'): return any(s.owns(x) for x in t[1:])
        return False
    def vars(s,t):
        if t[0]=='Option': return {'None':None,'Some':t[1]}
        if t[0]=='Result': return {'Ok':t[1],'Err':t[2]}
        if t[0] in s.u: return s.u[t[0]]
    def bad(s,l,m): raise Err(f'line {l}: {m}')
    def wf(s,l,t):
        n=t[0]
        if n in INTS or n in('bool','byte','unit') or n in s.s or n in s.u: return
        if n in('Option','Result','HeapArray','Array','ref','span'):
            for x in t[1:]:
                if isinstance(x,tuple): s.wf(l,x)
            if n=='HeapArray' and (t[1][0] in s.u or t[1][0] in('Option','Result') or s.owns(t[1])): s.bad(l,'HeapArray element')
            return
        s.bad(l,f'unknown type {show(t)}')
    def bindname(s,l,n,t):
        if n in RES: s.bad(l,f'reserved {n}')
        if n in CORE or n in s.f: s.bad(l,f'name {n} hides a function')
        if n in s.sc[-1]: s.bad(l,f'{n} already bound in this scope')
        s.id+=1;s.sc[-1][n]=(s.id,t);s.names[s.id]=n
    def look(s,l,n):
        for d in reversed(s.sc):
            if n in d: return d[n]
        s.bad(l,f'unknown name {n}')
    def fn(s,n,ps,r,b,l):
        if n in RES|CORE: s.bad(l,f'reserved {n}')
        for x,t in ps: s.wf(l,t)
        s.wf(l,r)
        if r[0] in('ref','span'): s.bad(l,'borrowed result')
        for f in s.s.values():
            for t in f.values():
                s.wf(l,t)
                if t[0] in s.u or t[0] in('Array','Option','Result','ref','span'): s.bad(l,'field type')
        s.sc=[{}];s.id=0;s.names={};s.gone=set();s.r=r;s.loops=[];s.loans=[]
        for x,t in ps: s.bindname(l,x,t)
        t=s.blk(b)
        if s.gone is not None: s.same(l,t,r,'result');s.left(l,0)
    def left(s,l,d):
        for sc in s.sc[d:]:
            for n,(i,t) in sc.items():
                if s.owns(t) and i not in s.gone: s.bad(l,f'{n} still owned at exit')
    def same(s,l,a,b,w=''):
        if a==NV: return
        if a!=b:
            if a[0]==b[0] and a[0] in('ref','span') and a[1]=='write' and a[2]==b[2]: return
            s.bad(l,f'{w} type {show(a)} != {show(b)}')
    def blk(s,b,binds=()):
        s.sc.append({})
        for n,t in binds: s.bindname(b[1],n,t)
        s.sc.append({}) if binds else None
        for it in b[2]:
            if s.gone is None: s.bad(it[1],'unreachable')
            k,l=it[0],it[1]
            if k=='let': t=s.e(it[3]);s.chk(l);s.bindname(l,it[2],t)
            elif k=='des':
                t=s.e(it[4]);s.same(l,t,(it[2],))
                if sorted(f for f,_ in it[3])!=sorted(s.s[it[2]]): s.bad(l,'pattern fields')
                for f,n in it[3]: s.bindname(l,n,s.s[it[2]][f])
            elif k=='ex':
                t=s.e(it[2])
                if s.gone is not None and s.owns(t): s.bad(l,'discarding an owner')
            elif k=='ret':
                if s.loans: s.bad(l,'return inside loan')
                t=s.e(it[2]);s.same(l,t,s.r,'return');s.left(l,0);s.gone=None
            elif k=='brk':
                L=s.loops[-1] if s.loops else s.bad(l,'break outside loop')
                t=s.e(it[2])
                if L['t'] is None: L['t']=t
                s.same(l,t,L['t'],'break');s.left(l,L['d']);L['x'].append(s.cut(L['d']));s.gone=None
            elif k=='cont':
                L=s.loops[-1] if s.loops else s.bad(l,'continue outside loop')
                if len(it[2])!=len(L['p']): s.bad(l,'continue arity')
                for a,t in zip(it[2],L['p']): s.same(l,s.e(a),t,'continue')
                s.left(l,L['d'])
                if s.cut(L['d'])!=L['g']: s.bad(l,'owner consumed around loop')
                s.gone=None
        t=NV if s.gone is None else U
        if b[3] is not None:
            if s.gone is None: s.bad(b[1],'unreachable tail')
            t=s.e(b[3])
        if s.gone is None: t=NV
        else: s.left(b[1],-2 if binds else -1)
        s.sc.pop()
        if binds: s.sc.pop()
        return t
    def cut(s,d):
        keep={i for sc in s.sc[:d] for i,_ in sc.values()};return s.gone&keep
    def chk(s,l):
        if s.gone is None: s.bad(l,'value from a block that never completes')
    def arms(s,l,fs):
        g=s.gone;R=NV;out=None
        for f in fs:
            s.gone=set(g);t=f()
            if s.gone is not None:
                if R==NV: R=t
                elif t!=R: s.bad(l,f'arms {show(R)} / {show(t)}')
                live={i for sc in s.sc for i,_ in sc.values()};x=s.gone&live
                if out is not None and out!=x: s.bad(l,'arms leave different owners: '+','.join(s.names[i] for i in out^x))
                out=x
        s.gone=out;return R
    def term(s,e):
        if e[0]=='bin' and e[2] in('&&','||','==','!=','<','<=','>','>='): return
        if e[0] in('not','lit','var','fld'): return
        if e[0]=='block' and not e[2]: return
        if e[0]=='call' and e[2] in s.f: return
        s.bad(e[1],f'not a bool term of 7.4: {e[0]}')
    def pure(s,e):
        k=e[0]
        if k=='lit' or k=='var': return
        if k=='fld':
            if s.look(e[1],e[2][2])[1][0]=='ref': s.bad(e[1],'assert reads through a ref')
            return
        if k=='bin' and e[2] not in('<<','>>'): s.pure(e[3]);s.pure(e[4]);return
        if k=='not': s.pure(e[2]);return
        if k=='block' and not e[2] and e[3]: s.pure(e[3]);return
        if k=='call' and e[2]=='len' and e[3][0][0]=='var': return
        s.bad(e[1],f'not allowed in assert (8.4): {k}')
    def e(s,x):
        t=s.e0(x);x.append(('T',t));return t
    def e0(s,x):
        k,l=x[0],x[1]
        if k=='lit': return x[2]
        if k=='block': return s.blk(x)
        if k=='var':
            i,t=s.look(l,x[2])
            if s.owns(t):
                if i in s.gone: s.bad(l,f'{x[2]} already consumed')
                if i in s.loans: s.bad(l,f'{x[2]} consumed while lent')
                s.gone.add(i)
            return t
        if k=='fld':
            i,t=s.look(l,x[2][2]);r=t[0]=='ref';b=t[2] if r else t
            if b[0] not in s.s or x[3] not in s.s[b[0]]: s.bad(l,f'no field {x[3]} in {show(b)}')
            f=s.s[b[0]][x[3]]
            if r: return ('ref',t[1],f)
            if s.owns(f): s.bad(l,'partial move')
            if i in s.gone: s.bad(l,'use after move')
            return f
        if k=='not': s.term(x[2]);s.same(l,s.e(x[2]),B);return B
        if k=='bin':
            o=x[2]
            if o in('&&','||'):
                s.term(x[3]);s.term(x[4]);s.same(l,s.e(x[3]),B);s.same(l,s.e(x[4]),B);return B
            a=s.e(x[3]);b=s.e(x[4])
            if o in('<<','>>'):
                if a[0][0]!='u' or a==Z or b!=Z: s.bad(l,'shift types')
                return a
            if a!=b or a[0] not in INTS: s.bad(l,f'{show(a)} {o} {show(b)}')
            if a[0][0]=='m' and o not in('+','-','*','==','!='): s.bad(l,'modular op')
            return B if o in('==','!=','<','<=','>','>=') else a
        if k=='conv':
            a=s.e(x[3]);t=x[2]
            A,T=a[0],t[0]
            if A==T: s.bad(l,f'same-type conversion {T}')
            if 'byte' in(A,T):
                if {A,T}!={'byte','u8'}: s.bad(l,'byte conversion')
            elif A not in INTS: s.bad(l,f'convert {show(a)}')
            elif 'm' in(A[0],T[0]) and 'usize' not in(A,T): s.bad(l,f'{A} -> {T}')
            return t
        if k=='if':
            s.same(l,s.e(x[2]),B,'condition');return s.arms(l,[lambda:s.blk(x[3]),lambda:s.blk(x[4])])
        if k=='match':
            t=s.e(x[2]);ref=t[0]=='ref';b=t[2] if ref else t;v=s.vars(b)
            if not v: s.bad(l,f'match on {show(t)}')
            if sorted(a[0] for a in x[3])!=sorted(v): s.bad(l,'match arms')
            fs=[]
            for n,bi,bl in x[3]:
                if (bi is None)!=(v[n] is None): s.bad(l,f'pattern {n}')
                if bi=='_' and s.owns(v[n]): s.bad(l,'_ drops an owner')
                bd=[] if bi in(None,'_') else [(bi,('ref',t[1],v[n]) if ref else v[n])]
                fs.append(lambda bl=bl,bd=bd:s.blk(bl,bd))
            return s.arms(l,fs)
        if k=='loop':
            ps=[(n,s.e(a)) for n,a in x[2]]
            for n,t in ps:
                if t[0] in('span','ref') or s.owns(t): s.bad(l,'loop parameter type')
            s.loops.append(dict(p=[t for _,t in ps],d=len(s.sc),g=set(s.gone),t=None,x=[]));sv=s.loans
            t=s.blk(x[3],ps or [('_none',U)])
            if s.gone is not None: s.bad(l,'loop body falls through')
            L=s.loops.pop()
            if L['x']:
                if any(y!=L['x'][0] for y in L['x']): s.bad(l,'breaks leave different owners')
                s.gone=set(L['x'][0]);return L['t']
            return NV
        if k=='loan':
            i,t=s.look(l,x[3])
            if t[0] in('span','ref'): s.bad(l,'loan of a borrow')
            if i in s.gone: s.bad(l,'loan of a consumed value')
            if x[4]: t=s.s[t[0]][x[4]]
            s.loans.append(i);sv=s.loops;s.loops=[]
            r=s.blk(x[6],[(x[5],('ref',x[2],t))]);s.loops=sv;s.loans.pop()
            if r[0] in('ref','span'): s.bad(l,'borrow escapes')
            return r
        if k=='heap':
            s.wf(l,x[2]);s.same(l,s.e(x[3][0]),Z);return ('Option',('HeapArray',x[2]))
        if k=='ctor':
            s.wf(l,x[2]);v=s.vars(x[2])
            if v is None or x[3] not in v: s.bad(l,f'no variant {x[3]}')
            if (x[4] is None)!=(v[x[3]] is None): s.bad(l,'ctor payload')
            if x[4]: s.same(l,s.e(x[4]),v[x[3]],'payload')
            return x[2]
        if k=='arr':
            if len(x[3])!=x[2][2]: s.bad(l,f'array count {len(x[3])}')
            for a in x[3]: s.same(l,s.e(a),x[2][1],'element')
            return x[2]
        if k=='mk':
            f=s.s.get(x[2][0]) or s.bad(l,f'no struct {show(x[2])}')
            if sorted(f)!=sorted(n for n,_ in x[3]): s.bad(l,'fields '+str(set(f)^{n for n,_ in x[3]}))
            for n,a in x[3]: s.same(l,s.e(a),f[n],n)
            return x[2]
        if k=='call':
            n=x[2]
            if n=='assert': s.pure(x[3][0]);s.same(l,s.e(x[3][0]),B);return U
            if n in CORE: return s.core(l,n,[s.e(a) for a in x[3]])
            if n not in s.f: s.bad(l,f'unknown function {n}')
            s.used.add(n);ps=s.f[n][0]
            if len(ps)!=len(x[3]): s.bad(l,f'{n} takes {len(ps)}')
            for a,(p,t) in zip(x[3],ps): s.same(l,s.e(a),t,f'{n}.{p}')
            return s.f[n][1]
        s.bad(l,k)
    def core(s,l,n,a):
        def need(i,*k):
            if i>=len(a) or a[i][0] not in k: s.bad(l,f'{n} argument {i+1}')
            return a[i]
        if n=='len': need(0,'span');return Z
        if n=='element': t=need(0,'span');s.same(l,a[1],Z);return ('ref',t[1],t[2])
        if n=='subspan': t=need(0,'span');s.same(l,a[1],Z);s.same(l,a[2],Z);return t
        if n=='array_span':
            t=need(0,'ref')
            if t[2][0] not in('HeapArray','Array'): s.bad(l,'array_span')
            return ('span',t[1],t[2][1])
        if n=='read':
            t=need(0,'ref')
            if s.owns(t[2]): s.bad(l,'read of an owner')
            return t[2]
        if n in('store','replace'):
            t=need(0,'ref')
            if t[1]!='write': s.bad(l,'write needed')
            if s.owns(t[2]) and (n=='store' or t[2][0]!='HeapArray'): s.bad(l,'owner place')
            s.same(l,a[1],t[2],n);return U if n=='store' else t[2]
        if n=='swap':
            if need(0,'ref')!=need(1,'ref') or a[0][1]!='write': s.bad(l,'swap')
            return U
        if n=='release_heap': need(0,'HeapArray');return U
        if n=='copy_elements':
            if a[0][0]!='span' or a[0][1]!='write' or a[1][0]!='span' or a[0][2]!=a[1][2]: s.bad(l,'copy_elements')
            return U
        s.bad(l,n)
class Heap:
    def __init__(s,a): s.a=a;s.live=True
class Ret(Exception): pass
class Brk(Exception): pass
class Cont(Exception): pass
def cp(v):
    if isinstance(v,dict): return {k:cp(x) for k,x in v.items()}
    if isinstance(v,list): return [cp(x) for x in v]
    return v
class R:
    def __init__(s,f,st,limit=None): s.f,s.s=f,st;s.al=s.fr=s.asr=0;s.live=set();s.limit=limit;s.cov=set()
    def zero(s,t):
        if t[0] in s.s: return {k:s.zero(x) for k,x in s.s[t[0]].items()}
        if t[0]=='Array': return [s.zero(t[1]) for _ in range(t[2])]
        return False if t[0]=='bool' else 0
    def call(s,n,a):
        ps,r,b,l=s.f[n];s.cov.add(n)
        try: return s.blk(b,[{p:[v] for (p,_),v in zip(ps,a)}])
        except Ret as e: return e.args[0]
    def trap(s,l,m): raise Err(f'RUN line {l}: {m}')
    def blk(s,b,env):
        env=env+[{}]
        for it in b[2]:
            k=it[0]
            if k=='let': v=s.e(it[3],env);env[-1][it[2]]=[v]
            elif k=='des':
                v=s.e(it[4],env)
                for f,n in it[3]: env[-1][n]=[v[f]]
            elif k=='ex': s.e(it[2],env)
            elif k=='ret': raise Ret(s.e(it[2],env))
            elif k=='brk': raise Brk(s.e(it[2],env))
            elif k=='cont': raise Cont([s.e(a,env) for a in it[2]])
        return s.e(b[3],env) if b[3] is not None else None
    def rng(s,l,t,v):
        if t[0][0]=='m': return v%2**int(t[0][1:])
        if t[0]=='byte': return v
        lo,hi=INTS[t[0]]
        if not lo<=v<=hi: s.trap(l,f'{t[0]} out of range: {v}')
        return v
    def var(s,n,env):
        for d in reversed(env):
            if n in d: return d[n]
    def put(s,r,v):
        c,k=r;o=c[k]
        if isinstance(o,dict): o.update(cp(v))
        elif isinstance(o,list): o[:]=cp(v)
        else: c[k]=v
    def get(s,r): return cp(r[0][r[1]])
    def e(s,x,env):
        k,l=x[0],x[1]
        if k=='lit': return x[3]
        if k=='var': return cp(s.var(x[2],env)[0]) if x[-1][1][0] not in('ref','span') else s.var(x[2],env)[0]
        if k=='block': return s.blk(x,env)
        if k=='fld':
            v=s.var(x[2][2],env)[0]
            return (v[0][v[1]],x[3]) if x[-1][1][0]=='ref' else cp(v[x[3]])
        if k=='not': return not s.e(x[2],env)
        if k=='bin':
            o=x[2]
            if o=='&&': return s.e(x[3],env) and s.e(x[4],env)
            if o=='||': return s.e(x[3],env) or s.e(x[4],env)
            a=s.e(x[3],env);b=s.e(x[4],env);t=x[-1][1]
            if o=='==': return a==b
            if o=='!=': return a!=b
            if o=='<': return a<b
            if o=='<=': return a<=b
            if o=='>': return a>b
            if o=='>=': return a>=b
            if o=='<<' or o=='>>':
                n=int(t[0][1:])
                if b>=n: s.trap(l,'shift count')
                return (a<<b)%2**n if o=='<<' else a>>b
            if o in'/%':
                if b==0: s.trap(l,'zero divisor')
                q=abs(a)//abs(b);q=q if (a<0)==(b<0) else -q
                return s.rng(l,t,q if o=='/' else a-q*b)
            return s.rng(l,t,a+b if o=='+' else a-b if o=='-' else a*b)
        if k=='conv':
            v=s.e(x[3],env)
            if x[2][0][0]=='m':
                if v>=2**int(x[2][0][1:]): s.trap(l,'conversion range')
                return v
            return s.rng(l,x[2],v)
        if k=='if': return s.blk(x[3] if s.e(x[2],env) else x[4],env)
        if k=='match':
            v=s.e(x[2],env);ref=x[2][-1][1][0]=='ref'
            c=v[0][v[1]] if ref else v
            for n,b,bl in x[3]:
                if n==c[0]: return s.blk(bl,env+[{b:[(c,1) if ref else c[1]]}] if b not in(None,'_') else env)
        if k=='loop':
            a=[s.e(q,env) for _,q in x[2]]
            while 1:
                try: s.blk(x[3],env+[{n:[v] for (n,_),v in zip(x[2],a)}])
                except Brk as e: return e.args[0]
                except Cont as e: a=e.args[0]
        if k=='loan':
            c=s.var(x[3],env);r=(c[0],x[4]) if x[4] else (c,0)
            return s.blk(x[6],env+[{x[5]:[r]}])
        if k=='heap':
            n=s.e(x[3][0],env)
            if n>2**24 or (s.limit is not None and s.al>=s.limit): return ['None',None]
            h=Heap([s.zero(x[2]) for _ in range(n)])
            if n: s.al+=1;s.live.add(h)
            return ['Some',h]
        if k=='ctor': return [x[3],s.e(x[4],env) if x[4] else None]
        if k=='arr': return [s.e(a,env) for a in x[3]]
        if k=='mk': return {n:s.e(a,env) for n,a in x[3]}
        n=x[2];a=[s.e(q,env) for q in x[3]]
        if n=='assert':
            s.asr+=1
            if not a[0]: s.trap(l,'assert false')
            return None
        if n in s.f: return s.call(n,a)
        if n=='len': return a[0][2]
        if n=='element':
            if a[1]>=a[0][2]: s.trap(l,f'index {a[1]} of {a[0][2]}')
            return (a[0][0],a[0][1]+a[1])
        if n=='subspan':
            if a[1]>a[0][2] or a[2]>a[0][2]-a[1]: s.trap(l,f'subspan {a[1]},{a[2]} of {a[0][2]}')
            return (a[0][0],a[0][1]+a[1],a[2])
        if n=='array_span':
            v=a[0][0][a[0][1]];v=v.a if isinstance(v,Heap) else v;return (v,0,len(v))
        if n=='read': return s.get(a[0])
        if n=='store': s.put(a[0],a[1]);return None
        if n=='replace':
            o=a[0][0][a[0][1]]
            if isinstance(o,Heap): a[0][0][a[0][1]]=a[1];return o
            o=cp(o);s.put(a[0],a[1]);return o
        if n=='swap': p,q=s.get(a[0]),s.get(a[1]);s.put(a[0],q);s.put(a[1],p);return None
        if n=='release_heap':
            if a[0] in s.live: s.live.remove(a[0]);s.fr+=1
            elif a[0].a: s.trap(l,'double release')
            return None
        if n=='copy_elements':
            d,q=a
            if d[2]!=q[2]: s.trap(l,f'copy lengths {d[2]} {q[2]}')
            d[0][d[1]:d[1]+d[2]]=[cp(v) for v in q[0][q[1]:q[1]+q[2]]];return None
def main(p,limit=None):
    sys.setrecursionlimit(20000)
    src=open(p).read()
    try: u=P(src).unit()
    except Err as e: print(p,'SYNTAX',e);return 1
    c=C(*u)
    if c.errs: print(p,'STATIC');print('\n'.join('  '+e for e in c.errs));return 1
    dead=[n for n in u[0] if n not in c.used and n!='main']
    r=R(u[0],u[1],limit)
    try: r.call('main',[])
    except Err as e: print(p,e);return 1
    print(f'{p}: ok lines={src.count(chr(10))} asserts_run={r.asr} alloc={r.al} free={r.fr} live={len(r.live)} unused={dead} notrun={sorted(set(u[0])-r.cov-set(dead))}')
    return 0
if __name__=='__main__':
    lim=None;a=sys.argv[1:]
    if a[0]=='--allocs': lim=int(a[1]);a=a[2:]
    sys.exit(max(main(p,lim) for p in a))
