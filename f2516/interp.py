# Pankの小さな解釈器（コンパイラを使わない）。関数 f を実際の値で動かし、範囲外・桁あふれ・負の引き算・漏れを Bad で知らせる。
# 使える形: 数、bool、範囲、HeapArray、struct、Option、let／分解、if、match、loop、return、loan_read／loan_write、関数。
import re
M=2**64-1
class Bad(Exception): pass
class Ret(Exception): pass
class Brk(Exception): pass
class Cont(Exception): pass
class Slow(Exception): pass
TOK=re.compile(r'\s+|//[^\n]*|(\d+|[A-Za-z_]\w*|->|=>|::|<=|>=|==|!=|&&|\|\||[-+*/%<>=!{}()\[\],;:.@|&])')
def lex(s): return [t for t in TOK.findall(s) if t]
class Parse:
    def __init__(p,s): p.t=lex(s); p.i=0; p.fn={}; p.st={}; p.top()
    def pk(p,k=0): return p.t[p.i+k] if p.i+k<len(p.t) else ''
    def nx(p): p.i+=1; return p.t[p.i-1]
    def ex(p,x):
        if p.nx()!=x: raise SyntaxError(f'{x} expected near {" ".join(p.t[max(0,p.i-8):p.i+4])}')
    def ty(p):   # a type: name with optional <...>
        n=p.nx()
        if p.pk()=='<':
            d=0
            while True:
                x=p.nx(); d+=(x=='<')-(x=='>')
                if d==0: break
        return n
    def top(p):
        while p.pk():
            k=p.nx(); n=p.nx()
            if k=='struct':
                p.ex('{'); F=[]
                while p.pk()!='}':
                    F.append(p.nx()); p.ex(':'); p.ty()
                    if p.pk()==',': p.nx()
                p.nx(); p.st[n]=F
            elif k=='fn':
                p.ex('('); A=[]
                while p.pk()!=')':
                    A.append(p.nx()); p.ex(':'); p.ty()
                    if p.pk()==',': p.nx()
                p.nx(); p.ex('->'); p.ty(); p.fn[n]=(A,p.block())
            else: raise SyntaxError(k)
    def block(p):
        p.ex('{'); S=[]
        while p.pk()!='}': S.append(p.stmt())
        p.nx(); return ('block',S)
    def stmt(p):
        k=p.pk()
        if k=='let':
            p.nx(); n=p.nx()
            if p.pk()=='{':
                p.nx(); F=[]
                while p.pk()!='}':
                    a=p.nx(); b=a
                    if p.pk()==':': p.nx(); b=p.nx()
                    F.append((a,b))
                    if p.pk()==',': p.nx()
                p.nx(); n=F
            p.ex('='); e=p.expr(); p.ex(';'); return ('let',n,e)
        if k in('return','break'):
            p.nx(); e=p.expr() if p.pk()!=';' else ('unit',); p.ex(';'); return (k,e)
        if k=='continue': p.nx(); a=p.args(); p.ex(';'); return ('continue',a)
        e=p.expr()
        if p.pk()==';': p.nx(); return ('drop',e)
        return ('val',e)
    def args(p):
        p.ex('('); A=[]
        while p.pk()!=')':
            A.append(p.expr())
            if p.pk()==',': p.nx()
        p.nx(); return A
    def expr(p):
        a=p.add()
        if p.pk() in('<','<=','>','>=','==','!='): o=p.nx(); return ('bin',o,a,p.add())
        return a
    def add(p):
        a=p.mul()
        while p.pk() in('+','-'): o=p.nx(); a=('bin',o,a,p.mul())
        return a
    def mul(p):
        a=p.post()
        while p.pk() in('*','/','%'): o=p.nx(); a=('bin',o,a,p.post())
        return a
    def post(p):
        a=p.atom()
        while p.pk()=='@': p.nx(); a=('field',a,p.nx())
        return a
    def atom(p):
        k=p.pk()
        if k=='(' : p.nx(); e=p.expr(); p.ex(')'); return e
        if k=='{': return p.block()
        p.nx()
        if k.isdigit(): return ('num',int(k))
        if k in('unit','true','false'): return ('unit',) if k=='unit' else ('num',k=='true')
        if k=='if':
            p.ex('('); c=p.expr(); p.ex(')'); a=p.block(); b=('block',[])
            if p.pk()=='else': p.nx(); b=p.atom() if p.pk()=='if' else p.block()
            return ('if',c,a,b)
        if k=='match':
            e=p.expr(); p.ex('{'); A={}
            while p.pk()!='}':
                v=p.nx(); b=None
                if p.pk()=='(': p.nx(); b=p.nx(); p.ex(')')
                p.ex('=>'); A[v]=(b,p.block())
                if p.pk()==',': p.nx()
            p.nx(); return ('match',e,A)
        if k=='loop':
            p.ex('('); A=[]
            while p.pk()!=')':
                n=p.nx(); p.ex('='); A.append((n,p.expr()))
                if p.pk()==',': p.nx()
            p.nx(); return ('loop',A,p.block())
        if k in('loan_read','loan_write'):
            a=p.args()[0]; p.ex('{'); p.ex('|'); n=p.nx(); p.ex('|'); S=[]
            while p.pk()!='}': S.append(p.stmt())
            p.nx(); return ('loan',a,n,('block',S))
        if k in p.st and p.pk()=='{':
            p.nx(); F={}
            while p.pk()!='}':
                n=p.nx(); p.ex(':'); F[n]=p.expr()
                if p.pk()==',': p.nx()
            p.nx(); return ('new',F)
        if p.pk()=='<' and k in('Option','Array','try_heap_array'):
            p.i-=1; p.ty()
            if k=='Option': p.ex('::'); v=p.nx(); return ('opt',p.args()[0] if v=='Some' else None)
            if k=='Array':
                p.ex('{'); A=[]
                while p.pk()!='}':
                    A.append(p.expr())
                    if p.pk()==',': p.nx()
                p.nx(); return ('arr',A)
        if p.pk()=='(': return ('call',k,p.args())
        return ('var',k)
class Heap:
    def __init__(h,n): h.a=[0]*n; h.live=True
class Span:
    def __init__(s,a,o,n): s.a,s.o,s.n=a,o,n
class Ref:
    def __init__(r,get,put): r.get,r.put=get,put
class Run:
    def __init__(r,p,fail=0,steps=4000): r.p=p; r.heaps=[]; r.fail=fail; r.steps=steps; r.leaks=True
    def go(r,name,args):
        A,b=r.p.fn[name]; e={n:[v] for n,v in zip(A,args)}
        try: return r.block(b,e)
        except Ret as x: return x.args[0]
    def top(r,name,args):
        v=r.go(name,args)
        if any(h.live for h in r.heaps): raise Bad('leak')
        return v
    def block(r,b,e):
        e=dict(e); v=None
        for s in b[1]:
            v=None; k=s[0]
            if k=='let':
                x=r.ev(s[2],e)
                if isinstance(s[1],list):
                    for a,n in s[1]: e[n]=[x[a]]
                else: e[s[1]]=[x]
            elif k=='return': raise Ret(r.ev(s[1],e))
            elif k=='break': raise Brk(r.ev(s[1],e))
            elif k=='continue': raise Cont([r.ev(a,e) for a in s[1]])
            elif k=='drop': r.ev(s[1],e)
            else: v=r.ev(s[1],e)
        return v
    def place(r,x,e):
        if x[0]=='var': c=e[x[1]]; return (lambda:c[0]),(lambda v:c.__setitem__(0,v))
        g,_=r.place(x[1],e); b=g()
        if isinstance(b,Ref): b=b.get()
        return (lambda:b[x[2]]),(lambda v:b.__setitem__(x[2],v))
    def ev(r,x,e):
        r.steps-=1
        if r.steps<0: raise Slow
        k=x[0]
        if k=='num': return x[1]
        if k=='unit': return None
        if k=='var':
            v=e[x[1]][0]; return dict(v) if isinstance(v,dict) else v
        if k=='block': return r.block(x,e)
        if k=='if': return r.block(x[2],e) if r.ev(x[1],e) else r.ev(x[3],e)
        if k=='bin':
            a,b=r.ev(x[2],e),r.ev(x[3],e); o=x[1]
            if o=='-':
                if a<b: raise Bad('sub')
                return a-b
            if o in'+*':
                v=a+b if o=='+' else a*b
                if v>M: raise Bad('wrap')
                return v
            if o in'/%':
                if not b: raise Bad('div')
                return a//b if o=='/' else a%b
            return {'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b,'==':a==b,'!=':a!=b}[o]
        if k=='match':
            v=r.ev(x[1],e); n,b=x[2]['None' if v is None else 'Some']; q=dict(e)
            if n: q[n]=[v[0]]
            return r.block(b,q)
        if k=='opt': return None if x[1] is None else (r.ev(x[1],e),)
        if k=='new': return {n:r.ev(v,e) for n,v in x[1].items()}
        if k=='arr': return [r.ev(v,e) for v in x[1]]
        if k=='field': g,_=r.place(x,e); return g()
        if k=='loan': g,s=r.place(x[1],e); return r.block(x[3],{**e,x[2]:[Ref(g,s)]})
        if k=='loop':
            v=[r.ev(a,e) for _,a in x[1]]
            while True:
                r.steps-=1
                if r.steps<0: raise Slow
                q=dict(e); q.update({n:[a] for (n,_),a in zip(x[1],v)})
                try: r.block(x[2],q); raise SyntaxError('fall')
                except Brk as b: return b.args[0]
                except Cont as c: v=c.args[0]
        if k=='call': return r.call(x[1],x[2],e)
        raise SyntaxError(k)
    def call(r,f,A,e):
        if f=='array_span':
            if A[0][0]=='field': a=r.place(A[0],e)[0]()
            else: a=r.ev(A[0],e)
            if isinstance(a,Ref): a=a.get()
            if isinstance(a,Heap): return Span(a.a,0,len(a.a))
            return Span(a,0,len(a))
        if f=='store' or f=='read':
            t=r.place(A[0],e) if A[0][0]=='field' else None
            if t: g,s=t
            else: q=r.ev(A[0],e); g,s=q.get,q.put
            if f=='read': return g()
            return s(r.ev(A[1],e))
        v=[r.ev(a,e) for a in A]
        if f in('usize','u8','u64'):
            if f=='u8' and v[0]>255: raise Bad('conv')
            return int(v[0])
        if f=='len': return v[0].n
        if f=='element':
            s,i=v
            if i>=s.n: raise Bad('index')
            return Ref(lambda:s.a[s.o+i],lambda x:s.a.__setitem__(s.o+i,x))
        if f=='subspan':
            s,o,n=v
            if o+n>s.n: raise Bad('subspan')
            return Span(s.a,s.o+o,n)
        if f=='try_heap_array':
            r.fail-=1
            if r.fail==0 or v[0]>2**40: return None
            h=Heap(v[0]); r.heaps.append(h); return (h,)
        if f=='release_heap':
            if not v[0].live: raise Bad('double')
            v[0].live=False; return None
        return r.go(f,v)
def verdict(text,inputs,name='f'):   # None if every input is fine; the first bad input otherwise. Second value: some input finished.
    p=Parse(text); ran=0
    for a in inputs:
        for fail in range(0,3) if 'try_heap_array' in text else (0,):
            args=[Span(list(x),0,len(x)) if isinstance(x,tuple) else x for x in a]
            try: Run(p,fail).top(name,args); ran+=1
            except Bad as b: return (a,fail,str(b)),ran
            except Slow: pass
    return None,ran
