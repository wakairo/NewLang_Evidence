# 小さい部分のPank（数、if、loop、span、関数の呼出し）を構文から直に実行する。コンパイラは使わない。範囲の外の計算・変換・ずらし・割り算・添字は Bad。
import re
class Bad(Exception): pass
class Ret(Exception): pass
class Brk(Exception): pass
class Con(Exception): pass
class Stop(Exception): pass
class Long(Exception): pass
T=re.compile(r'\s*(::|->|<<|<=|>=|==|!=|&&|\|\||[A-Za-z_]\w*|\d+|.)')
R={'usize':(0,2**64-1)}
for b in(8,16,32,64): R[f'u{b}']=R[f'm{b}']=(0,2**b-1); R[f'i{b}']=(-2**(b-1),2**(b-1)-1)
def toks(t):
    o=[]
    for m in T.finditer(t):
        if m[1].strip(): o.append((m[1],m.start(1)))
    r=[]; i=0
    while i<len(o):
        if o[i][0]=='>' and i+1<len(o) and o[i+1]==('>',o[i][1]+1): r.append('>>'); i+=2
        else: r.append(o[i][0]); i+=1
    return r
OPS={'+','-','*','/','%','<<','>>','<','<=','>','>=','==','!='}
class P:
    def __init__(s,t): s.t=toks(t)+['<end>']*3; s.i=0
    def pk(s,k=0): return s.t[s.i+k]
    def eat(s,x=None):
        y=s.t[s.i]; assert x is None or x==y,(x,y,s.t[max(0,s.i-8):s.i+4]); s.i+=1; return y
    def ty(s):
        a=s.eat()
        if s.pk()=='<':
            s.eat(); a+='<'+s.ty()
            while s.pk()==',': s.eat(); a+=','+s.ty()
            s.eat('>'); a+='>'
        return a
    def prog(s):
        F={}
        while s.pk()=='fn':
            s.eat(); n=s.eat(); s.eat('('); ps=[]
            while s.pk()!=')':
                v=s.eat(); s.eat(':'); ps.append((v,s.ty()))
                if s.pk()==',': s.eat()
            s.eat(')'); s.eat('->'); s.ty(); F[n]=(ps,s.block())
        assert s.pk()=='<end>',s.t[s.i:s.i+5]; return F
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
        a=s.cmp()
        while s.pk() in('&&','||'): o=s.eat(); a=(o,a,s.cmp())
        return a
    def cmp(s):
        a=s.term()
        while s.pk() in OPS: o=s.eat(); a=('op',o,a,s.term())
        return a
    def term(s):
        if s.pk()=='-': s.eat(); return ('neg',s.term())
        return s.atom()
    def atom(s):
        t=s.pk()
        if t=='{': return s.block()
        s.eat()
        if t=='if': s.eat('('); c=s.expr(); s.eat(')'); a=s.block(); s.eat('else'); return('if',c,a,s.block() if s.pk()=='{' else s.expr())
        if t=='loop':
            s.eat('('); V=[]
            while s.pk()!=')':
                n=s.eat(); s.eat('='); V.append((n,s.expr()))
                if s.pk()==',': s.eat()
            s.eat(')'); return('loop',V,s.block())
        if t in('break','return'): return(t,s.expr())
        if t=='unit': return('unit',)
        if t in('true','false'): return('con',t=='true')
        if t in R and s.pk()=='(':
            if s.pk(1).isdigit() and s.pk(2)==')': s.eat(); v=int(s.eat()); s.eat(')'); return('con',(v,t))
            if s.pk(1)=='-' and s.pk(2).isdigit() and s.pk(3)==')': s.eat(); s.eat(); v=-int(s.eat()); s.eat(')'); return('con',(v,t))
            return('conv',t,s.args()[0])
        if s.pk()=='(': return('call',t,s.args())
        return ('var',t)
class M:
    def __init__(s,text,steps=20000): s.F=P(text).prog(); s.steps=steps
    def fn(s,n,a):
        ps,b=s.F[n]; 
        try: return s.ev(b,{p:v for (p,_),v in zip(ps,a)})
        except Ret as r: return r.args[0]
    def run(s,n,a):
        s.n=0
        try: return ('値',s.fn(n,a))
        except Bad as e: return ('危険',str(e))
        except Stop: return ('assert',None)
        except Long: return ('長い',None)
    def ev(s,e,E):
        s.n+=1
        if s.n>s.steps: raise Long()
        k=e[0]
        if k=='unit': return None
        if k=='con': return e[1]
        if k=='var': return E[e[1]]
        if k=='block':
            E=dict(E)
            for n,x in e[1]:
                v=s.ev(x,E)
                if n: E[n]=v
            return s.ev(e[2],E)
        if k=='if': return s.ev(e[2] if s.ev(e[1],E) else e[3],E)
        if k=='&&': return s.ev(e[1],E) and s.ev(e[2],E)
        if k=='||': return s.ev(e[1],E) or s.ev(e[2],E)
        if k=='neg':
            v,t=s.ev(e[1],E); assert t[0]=='m'; return (-v%(R[t][1]+1),t)
        if k=='conv':
            v,t=s.ev(e[2],E); lo,hi=R[e[1]]
            if not lo<=v<=hi: raise Bad(f'{e[1]}({v})')
            return (v,e[1])
        if k=='op':
            a,b=s.ev(e[2],E),s.ev(e[3],E); o=e[1]
            if isinstance(a,bool): return (a==b) if o=='==' else a!=b
            x,y=a[0],b[0]; t=a[1]; lo,hi=R[t]
            if o in('<','<=','>','>=','==','!='): return {'<':x<y,'<=':x<=y,'>':x>y,'>=':x>=y,'==':x==y,'!=':x!=y}[o]
            if o in('<<','>>'):
                if y>=(hi+1).bit_length()-1: raise Bad(f'{x}{o}{y}')
                return ((x<<y)&hi if o=='<<' else x>>y,t)
            if o in'/%':
                if y==0: raise Bad(o)
                q=abs(x)//abs(y)*(1 if (x<0)==(y<0) else -1); r=q if o=='/' else x-q*y
                if not lo<=q<=hi: raise Bad(f'{x}{o}{y}')
            else: r={'+':x+y,'-':x-y,'*':x*y}[o]
            if t[0]=='m': r%=hi+1
            if not lo<=r<=hi: raise Bad(f'{x}{o}{y}')
            return (r,t)
        if k in('break','return'): raise (Brk if k=='break' else Ret)(s.ev(e[1],E))
        if k=='loop':
            V=[s.ev(x,E) for _,x in e[1]]
            while 1:
                try: s.ev(e[2],{**E,**dict(zip([n for n,_ in e[1]],V))}); raise SystemExit('loopの本体が抜けた')
                except Con as c: V=c.args[0]
                except Brk as b: return b.args[0]
        f=e[1]; a=[s.ev(x,E) for x in e[2]]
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
        return s.fn(f,a)
