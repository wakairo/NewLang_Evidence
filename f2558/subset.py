# くり返しの乱数で使う小さい部分のPankを、構文から直に実行する（コンパイラを使わない）。範囲の外の計算・添字・切出しで「危険」。
#   python3 subset.py wider1.nl wider2.nl wider3.nl     全部の入力で動かし、危険な入力と、実行されなかった計算を出す
import re,sys,itertools
class Bad(Exception): pass
class Ret(Exception): pass
class Brk(Exception): pass
class Con(Exception): pass
class Stop(Exception): pass
T=re.compile(r'\s*(::|->|<=|>=|==|!=|[A-Za-z_]\w*|\d+|.)')
class P:
    def __init__(s,t): s.t=[m[1] for m in T.finditer(t) if m[1].strip()]; s.i=0; s.sites=[]
    def pk(s,k=0): return s.t[s.i+k]
    def eat(s,x=None):
        y=s.t[s.i]; assert x is None or x==y,(x,y,s.t[s.i-8:s.i+4]); s.i+=1; return y
    def block(s):
        s.eat('{'); L=[]; tail=('unit',)
        while s.pk()!='}':
            if s.pk()=='let': s.eat(); n=s.eat(); s.eat('='); e=s.expr(); s.eat(';'); L.append((n,e))
            else:
                e=s.expr()
                if s.pk()==';': s.eat(); L.append((None,e))
                else: tail=e
        s.eat('}'); return ('block',L,tail)
    def args(s):
        s.eat('('); a=[]
        while s.pk()!=')':
            a.append(s.expr())
            if s.pk()==',': s.eat()
        s.eat(')'); return a
    def expr(s):
        a=s.atom()
        while s.pk() in('+','-','<','<=','>','>=','==','!=','/','%'):
            o=s.eat(); b=s.atom(); a=('op',o,a,b,s.site(o))
        return a
    def site(s,o): s.sites.append((o,s.i,' '.join(s.t[max(0,s.i-3):s.i]))); return len(s.sites)-1
    def atom(s):
        t=s.pk()
        if t=='{': return s.block()
        s.eat()
        if t=='if': s.eat('('); c=s.expr(); s.eat(')'); a=s.block(); s.eat('else'); return('if',c,a,s.block())
        if t=='loop':
            s.eat('('); V=[]
            while s.pk()!=')':
                n=s.eat(); s.eat('='); V.append((n,s.expr()))
                if s.pk()==',': s.eat()
            s.eat(')'); return('loop',V,s.block())
        if t in('break','return'): return(t,s.expr())
        if t=='unit': return('unit',)
        if s.pk()=='(':
            a=s.args()
            if t in('u8','usize'): return('lit',int(a[0][1]),t)
            return('call',t,a,s.site(t) if t in('element','subspan','assert') else None)
        return ('num',int(t)) if t.isdigit() else ('var',t)
def ev(e,E,hit):
    k=e[0]
    if k=='unit': return None
    if k=='lit': return (e[1],e[2])
    if k=='num': return e[1]
    if k=='var': return E[e[1]]
    if k=='block':
        E=dict(E)
        for n,x in e[1]:
            v=ev(x,E,hit)
            if n: E[n]=v
        return ev(e[2],E,hit)
    if k=='if': return ev(e[2] if ev(e[1],E,hit) else e[3],E,hit)
    if k=='op':
        a,b=ev(e[2],E,hit),ev(e[3],E,hit)
        if isinstance(a,bool): return (a==b) if e[1]=='==' else a!=b
        assert a[1]==b[1]; x,y=a[0],b[0]; o=e[1]; hit.add(e[4])
        if o in('<','<=','>','>=','==','!='): return {'<':x<y,'<=':x<=y,'>':x>y,'>=':x>=y,'==':x==y,'!=':x!=y}[o]
        if o in'/%' and y==0: raise Bad(o)
        r={'+':x+y,'-':x-y,'/':x//(y or 1),'%':x%(y or 1)}[o]
        if not 0<=r<(256 if a[1]=='u8' else 2**64): raise Bad(f'{x}{o}{y}')
        return (r,a[1])
    if k in('break','return'): raise (Brk if k=='break' else Ret)(ev(e[1],E,hit))
    if k=='loop':
        V=[ev(x,E,hit) for _,x in e[1]]
        for _ in range(100000):
            try: ev(e[2],{**E,**dict(zip([n for n,_ in e[1]],V))},hit); raise SystemExit('loopの本体が抜けた')
            except Con as c: V=c.args[0]
            except Brk as b: return b.args[0]
        raise Bad('終わらない')
    if k=='call':
        a=[ev(x,E,hit) for x in e[2]]; f=e[1]
        if e[3] is not None: hit.add(e[3])
        if f=='continue': raise Con(a)
        if f=='assert':
            if not a[0]: raise Stop()
            return None
        if f=='len': return (len(a[0]),'usize')
        if f=='read': return a[0]
        if f=='element':
            if a[1][0]>=len(a[0]): raise Bad('element')
            return (a[0][a[1][0]],'u8')
        if f=='subspan':
            if a[1][0]+a[2][0]>len(a[0]): raise Bad('subspan')
            return a[0][a[1][0]:a[1][0]+a[2][0]]
        raise KeyError(f)
def load(t):
    m=re.search(r'fn f\((.*?)\) -> \w+ (\{.*\})\n?fn main',t,re.S); p=P(m[2]+' ;'); ps=[tuple(x.strip() for x in q.split(':',1)) for q in re.findall(r'\w+: (?:span<[^>]*>|\w+)',m[1])]; return ps,p.block(),p.sites
if __name__=='__main__':
    for f in sys.argv[1:]:
        ps,b,S=load(open(f).read()); hit=set(); bad=[]; n=stop=0
        D={'u8':[(i,'u8') for i in range(256)],'usize':[(i,'usize') for i in(*range(14),2**64-2,2**64-1)],'bool':[False,True]}
        R=[D[t] if t in D else [[(7*j+k)%5 for j in range(l)] for l in range(12) for k in((0,1) if l else (0,))] for _,t in ps]
        for v in itertools.product(*R):
            n+=1
            try: ev(b,dict(zip([x for x,_ in ps],v)),hit)
            except Ret: pass
            except Stop: stop+=1
            except Bad as e: bad.append((v,str(e)))
        print(f.split('/')[-1],'入力',n,'assertで止まる',stop,'危険',len(bad),bad[:2],'実行されなかった計算',[S[i][2] for i in range(len(S)) if i not in hit and S[i][0] in('+','-','element','subspan')])
