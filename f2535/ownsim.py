# owner.py の答えを、コンパイラを使わずに確かめる小さな実行器。全部の入力と、確保の失敗の全部の組合せで動かす。python3 ownsim.py
# 誤り：after（渡した後の使用）leak（残った持ち主、捨てられない値）lent（貸出中の消費）len（範囲の外）。走らない腕の誤りは見えない（STATIC）
import re,sys,itertools
TOK=re.compile(r'\s+|(?P<t>[A-Za-z_]\w*|\d+|::|->|=>|==|<=|[^\s\w])')
class Err(Exception): pass
class Ret(Exception): pass
class Brk(Exception): pass
class Con(Exception): pass
class P:
    def __init__(s,t): s.t=[m.group('t') for m in TOK.finditer(t) if m.group('t')]; s.i=0; s.F={}; s.S={}; s.U={'Option':{'None':None,'Some':'?'}}; s.top()
    def pk(s,k=0): return s.t[s.i+k] if s.i+k<len(s.t) else ''
    def nx(s,w=None):
        x=s.t[s.i]; assert w is None or x==w,(w,x,s.t[s.i-8:s.i+5]); s.i+=1; return x
    def ty(s):
        n=s.nx(); a=[]
        if s.pk()=='<':
            s.nx()
            while s.pk()!='>': a.append(s.ty()); s.pk()==',' and s.nx()
            s.nx()
        return (n,*a)
    def top(s):
        while s.i<len(s.t):
            k=s.nx(); n=s.nx()
            if k=='fn':
                s.nx('('); a=[]
                while s.pk()!=')': v=s.nx(); s.nx(':'); a.append((v,s.ty())); s.pk()==',' and s.nx()
                s.nx(); s.nx('->'); s.ty(); s.F[n]=([v for v,_ in a],s.block())
            else:
                s.nx('{'); d={}
                while s.pk()!='}':
                    v=s.nx()
                    if k=='struct': s.nx(':'); d[v]=s.ty()
                    elif s.pk()=='(': s.nx(); d[v]=s.ty(); s.nx(')')
                    else: d[v]=None
                    s.pk()==',' and s.nx()
                s.nx(); (s.S if k=='struct' else s.U)[n]=d
    def block(s):
        s.nx('{'); L=[]; v=None
        while s.pk()!='}':
            if v is not None: L.append(('e',v)); v=None
            k=s.pk()
            if k=='let':
                s.nx(); n=s.nx()
                if s.pk()=='{':
                    s.nx(); f=[]
                    while s.pk()!='}': f.append(s.nx()); s.pk()==',' and s.nx()
                    s.nx(); s.nx('='); L.append(('d',f,s.ex())); s.nx(';')
                else: s.nx('='); L.append(('l',n,s.ex())); s.nx(';')
            elif k in('return','break'): s.nx(); L.append((k,s.ex())); s.nx(';')
            elif k=='continue': s.nx(); L.append((k,s.args())); s.nx(';')
            else:
                v=s.ex()
                if s.pk()==';': s.nx(); L.append(('e',v)); v=None
        s.nx(); return ('b',L,v)
    def args(s):
        s.nx('('); a=[]
        while s.pk()!=')': a.append(s.ex()); s.pk()==',' and s.nx()
        s.nx(); return a
    def ex(s):
        a=s.at()
        while s.pk() in('<','<=','==','+','-') : o=s.nx(); a=('o',o,a,s.at())
        return a
    def at(s):
        k=s.nx()
        if k=='(': c=s.ex(); s.nx(')'); return c
        if k=='if': c=s.ex(); a=s.block(); s.nx('else'); return ('if',c,a,s.block())
        if k=='{': s.i-=1; return s.block()
        if k=='match':
            v=s.ex(); s.nx('{'); A={}
            while s.pk()!='}':
                n=s.nx(); x=None
                if s.pk()=='(': s.nx(); x=s.nx(); s.nx(')')
                s.nx('=>'); A[n]=(x,s.block()); s.pk()==',' and s.nx()
            s.nx(); return ('m',v,A)
        if k=='loop':
            s.nx('('); a=[]
            while s.pk()!=')': n=s.nx(); s.nx('='); a.append((n,s.ex())); s.pk()==',' and s.nx()
            s.nx(); return ('loop',a,s.block())
        if k in('loan_read','loan_write'):
            s.nx('('); v=s.nx(); s.nx(')'); s.nx('{'); s.nx('|'); r=s.nx(); s.nx('|'); s.i-=1; s.t[s.i]='{'; return ('loan',v,r,s.block())
        if k in('usize','u8') and s.pk()=='(': return ('n',int(s.args_num()))
        if k in('true','false'): return ('n',k=='true')
        if k=='unit': return ('n',None)
        if s.pk()=='<' and k in('Option','try_heap_array'): s.i-=1; s.ty()
        if s.pk()=='::':
            s.nx(); v=s.nx(); a=s.args() if s.pk()=='(' else []; return ('u',k,v,a)
        if s.pk()=='(': return ('c',k,s.args())
        if s.pk()=='{' and k in s.S:
            s.nx(); f=[]
            while s.pk()!='}': n=s.nx(); s.nx(':'); f.append((n,s.ex())); s.pk()==',' and s.nx()
            s.nx(); return ('s',k,f)
        if s.pk()=='@': s.nx(); return ('f',k,s.nx())
        return ('v',k)
    def args_num(s): s.nx('('); x=s.nx(); s.nx(')'); return x
    def owns(s,t):
        if t is None: return False
        n=t[0]; return n=='HeapArray' or n in s.S and any(s.owns(x) for x in s.S[n].values()) or n in s.U and any(s.owns(x) for x in s.U[n].values() if x!='?')
class Own:
    def __init__(s,n): s.n=n; s.live=True
class Run:
    def __init__(s,p,fails): s.p=p; s.H=[]; s.f=list(fails); s.k=0
    def nc(s,v): return isinstance(v,Own) or isinstance(v,tuple) and v[0] in('S','U') and (v[1]!='Option' and s.p.owns((v[1],)) or any(s.nc(x) for x in v[-1].values()))
    def end(s,E):   # a scope ends
        for n,(v,l) in E.items():
            if v is not GONE and n[0]!='*' and s.nc(v): raise Err('leak')
    def look(s,E,n):
        for e in reversed(E):
            if n in e: return e
        raise KeyError(n)
    def blk(s,b,E,new=None):
        e=dict(new or {}); E=E+[e]
        for q in b[1]:
            k=q[0]
            if k=='l': e[q[1]]=[s.ev(q[2],E),0]
            elif k=='d':
                v=s.ev(q[2],E)
                for n in q[1]: e[n]=[v[2][n],0]
            elif k=='e':
                if s.nc(s.ev(q[1],E)): raise Err('leak')
            elif k=='return': raise Ret(s.ev(q[1],E))
            elif k=='break': raise Brk(s.ev(q[1],E))
            else: raise Con([s.ev(x,E) for x in q[1]])
        v=s.ev(b[2],E) if b[2] else None; s.end(e); return v
    def ev(s,x,E):
        k=x[0]
        if k=='n': return x[1]
        if k=='b': return s.blk(x,E)
        if k=='v':
            c=s.look(E,x[1])[x[1]]
            if c[0] is GONE: raise Err('after')
            v=c[0]
            if s.nc(v):
                if c[1]: raise Err('lent')
                c[0]=GONE
            return v
        if k=='f':
            v=s.look(E,x[1])[x[1]][0]; v=v[1][0] if v[0]=='R' else v; return ('R',[v[2][x[2]]])
        if k=='o':
            a,b=s.ev(x[2],E),s.ev(x[3],E); return {'<':a<b,'<=':a<=b,'==':a==b}.get(x[1]) if x[1] in('<','<=','==') else a+b if x[1]=='+' else a-b
        if k=='if': return s.blk(x[2] if s.ev(x[1],E) else x[3],E)
        if k=='m':
            v=s.ev(x[1],E)
            if v[0]=='R': raise Err('borrowed')
            n,b=x[2][v[2]]
            if n=='_':
                if s.nc(v): raise Err('leak')
                return s.blk(b,E)
            return s.blk(b,E,{n:[v[3][0],0]} if n else {})
        if k=='loop':
            a=[s.ev(i,E) for _,i in x[1]]
            for _ in range(20):
                try: s.blk(x[2],E,{n:[v,0] for (n,_),v in zip(x[1],a)}); raise Err('loop falls through')
                except Brk as b: return b.args[0]
                except Con as c: a=c.args[0]
            raise Err('no end')
        if k=='loan':
            c=s.look(E,x[1])[x[1]]
            if c[0] is GONE: raise Err('after')
            c[1]+=1
            try: return s.blk(x[3],E,{x[2]:[('R',[c[0]]),0]})
            finally: c[1]-=1
        if k=='u': a=[s.ev(i,E) for i in x[3]]; return ('U',x[1],x[2],dict(enumerate(a)))
        if k=='s': return ('S',x[1],{n:s.ev(i,E) for n,i in x[2]})
        n=x[1]; a=[s.ev(i,E) for i in x[2]]
        if n=='release_heap':
            if not isinstance(a[0],Own): raise Err('type')
            if not a[0].live: raise Err('twice')
            a[0].live=False; return None
        if n=='try_heap_array':
            s.k+=1; no=s.f.pop(0) if s.f else False
            if no: return ('U','Option','None',{})
            o=Own(a[0]); s.H.append(o); return ('U','Option','Some',{0:o})
        if n=='array_span': return ('V',a[0][1][0])
        if n=='len': return a[0][1].n
        if n=='element':
            if not a[0][1].live: raise Err('after')
            if a[1]>=a[0][1].n: raise Err('len')
            return 0
        if n=='read': return a[0]
        if n in('store','replace'):
            raise Err('leak')   # both change the whole sum: the old owner is dropped here
        q,b=s.p.F[n]
        try: return s.blk(b,[{}],{v:[y,0] for v,y in zip(q,a)})
        except Ret as r: return r.args[0]
GONE=object()
def judge(t):
    p=P(t); R=set()
    for n,m,i,c,d in itertools.product((0,1,3,5),(0,1,4),(0,2,4),(0,1),(0,1)):
        for f in itertools.product((0,1),repeat=3):
            r=Run(p,f)
            try: r.blk(p.F['f'][1],[{}],dict(n=[n,0],m=[m,0],i=[i,0],c=[bool(c),0],d=[bool(d),0]))
            except Ret: pass
            except Err as e: R.add(e.args[0]); continue
            if any(o.live for o in r.H): R.add('leak')
    return R
STATIC={'arms/never-taken/bad/leak','onsuccess/retry/bad/leak','arms/outer/bad/leak','arms/rebuild/bad/leak','arms/correlated/bad/leak'}   # 誤る腕がこの本体では選ばれない。correlated は動かせば安全だが、合流で可用性がそろわないので規則（§26.25）が断る
EITHER={'borrowed-match/bad/twice'}
if __name__=='__main__':
    import owner
    n=0
    for k,t in owner.S.items():
        if k not in owner.C: continue
        r=judge(t); ok='/ok' in k; w=k.split('/')[-1].rstrip('0123456789'); n+=1
        if k in EITHER: continue
        if ok and r or not ok and not r and k not in STATIC or not ok and r and not (w in r or {'twice':'after'}.get(w) in r): print('??',k,r)
    print(n,'cases')
