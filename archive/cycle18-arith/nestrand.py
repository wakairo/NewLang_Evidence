"""nestrand.py COMPILER SEED COUNT [BASE] : loops inside loops (at most three deep) that count up, count
down, start at the outer counter, and end with <, != or ==, with reads, writes, differences, sums and
quotients of the counters. The model runs an accepted program for small and for extreme arguments; a
step without a value (outside the span, below 0, over the top, divided by 0) is a false acceptance."""
import sys,random,subprocess,tempfile,pathlib,collections,itertools,re
from concurrent.futures import ThreadPoolExecutor
TOP=2**64-1
class Undefined(Exception): pass
class Stop(Exception): pass
class Ret(Exception): pass
OPS={'<':lambda a,b:a<b,'<=':lambda a,b:a<=b,'>':lambda a,b:a>b,'>=':lambda a,b:a>=b,'==':lambda a,b:a==b,'!=':lambda a,b:a!=b}
class G:
    def __init__(s,r): s.r=r; s.k=0
    def new(s,p): s.k+=1; return f'{p}_{s.k}'
    def val(s,V):
        q=s.r.random()
        if q<.7: return s.r.choice(V)
        return s.r.choice(['0','1','2','len(s)'])
    def expr(s,V):
        q=s.r.random()
        if q<.45: return s.val(V)
        return (s.r.choice('+--/*'),s.val(V),s.r.choice(['1','1',s.val(V)]))
    def cond(s,V): return (s.r.choice(list(OPS)),s.r.choice(V),s.val(V))
    def body(s,V,depth):
        out=[]; V=list(V)
        for _ in range(s.r.choice((0,1,1,2))):
            q=s.r.random()
            if q<.3:                                    # guarded or bare use of the span
                x=s.r.choice(V); out.append(('use',s.r.random()<.55,x,s.r.choice(['r','w'])))
            elif q<.55:
                x=s.new('t'); out.append(('let',x,s.expr(V))); V.append(x)
            elif q<.7: out.append(('ret',s.cond(V),s.val(V)))
            elif depth:
                x=s.new('r'); out.append(('loop',x,s.loop(V,depth-1))); V.append(x)
        if depth and not any(o[0]=='loop' for o in out): x=s.new('r'); out.append(('loop',x,s.loop(V,depth-1))); V.append(x)
        return out,V
    def loop(s,V,depth):
        i,c=s.new('i'),s.new('c'); up=s.r.random()<.75; end=s.r.choice(['len(s)','len(s)']+V)
        start=s.r.choice(['0','0','0',*V]) if up else end; two=s.r.random()<.6
        if s.r.random()<.05: start='1'
        first=(s.r.choice(['>=','>=','>=','==','==','>']),i,end) if up else (s.r.choice(['==','<=']),i,'0')
        W=V+[i]+([c] if two else []); lead=None
        if not up: lead=s.new('t'); W.append(lead)
        b,X=s.body(W,depth); extra=[('break',s.cond(X),s.val(X))] if s.r.random()<.3 else []
        step=(('+',i,'1') if s.r.random()<.9 else ('+',i,s.val(X))) if up else lead
        carry=s.r.choice([('+',c,'1'),c,s.r.choice(X),i,('/',c,'2')]) if two else None
        if two and s.r.random()<.35: cond=s.cond(X); carry=('if',cond,s.r.choice(X),c)
        return dict(i=i,c=c if two else None,start=start,cstart=s.val(V) if two else None,first=first,give=s.val(W[:len(V)+1+two]),lead=lead,body=b,extra=extra,step=step,carry=carry)
def sx(e,top=True):
    if isinstance(e,str): return e if not e.isdigit() else f'usize({e})'
    if e[0]=='if': return f'if ({sx(e[1][1])} {e[1][0]} {sx(e[1][2])}) {{ {sx(e[2])} }} else {{ {sx(e[3])} }}'
    q=f'{sx(e[1])} {e[0]} {sx(e[2])}'; return q
def show(L,p,kind):
    o=[]; q=p+'    '; c=lambda e:f'{sx(e[1])} {e[0]} {sx(e[2])}'
    o.append(f'loop ({L["i"]} = {sx(L["start"])}'+(f', {L["c"]} = {sx(L["cstart"])}' if L['c'] else '')+') {')
    w='return' if kind=='outer' else 'break'
    o.append(f'{q}if ({c(L["first"])}) {{ {w} {sx(L["give"])}; }} else {{ unit }};')
    if L['lead']: o.append(f'{q}let {L["lead"]} = {L["i"]} - usize(1);')
    o+=stmts(L['body'],q)
    for _,a,b in L['extra']: o.append(f'{q}if ({c(a)}) {{ {w} {sx(b)}; }} else {{ unit }};')
    o.append(f'{q}continue({sx(L["step"])}'+(f', {sx(L["carry"])}' if L['c'] else '')+');'); o.append(p+'}'); return '\n'.join(o)
def stmts(B,q):
    o=[]; c=lambda e:f'{sx(e[1])} {e[0]} {sx(e[2])}'
    for x in B:
        if x[0]=='let': o.append(f'{q}let {x[1]} = {sx(x[2])};')
        if x[0]=='ret': o.append(f'{q}if ({c(x[1])}) {{ return {sx(x[2])}; }} else {{ unit }};')
        if x[0]=='loop': o.append(f'{q}let {x[1]} = {show(x[2],q,"inner")};')
        if x[0]=='use':
            a=f'store(element(s, {x[2]}), u8(7));' if x[3]=='w' else f'store(element(s, {x[2]}), read(element(s, {x[2]})));'
            o.append(f'{q}if ({x[2]} < len(s)) {{ {a} }} else {{ unit }};' if x[1] else q+a)
    return o
class Run:
    def __init__(s,n): s.n=n; s.left=1500
    def v(s,e,E):
        if isinstance(e,str): return int(e) if e.isdigit() else s.n if e=='len(s)' else E[e]
        if e[0]=='if': return s.v(e[2] if s.t(e[1],E) else e[3],E)
        a,b=s.v(e[1],E),s.v(e[2],E)
        if e[0]=='/':
            if b==0: raise Undefined(e)
            return a//b
        r=a+b if e[0]=='+' else a-b if e[0]=='-' else a*b
        if not 0<=r<=TOP: raise Undefined(e)
        return r
    def t(s,c,E): return OPS[c[0]](s.v(c[1],E),s.v(c[2],E))
    def loop(s,L,E,outer):
        i=s.v(L['start'],E); c=s.v(L['cstart'],E) if L['c'] else None
        while True:
            s.left-=1
            if s.left<0: raise Stop
            F=dict(E); F[L['i']]=i
            if L['c']: F[L['c']]=c
            if s.t(L['first'],F): return s.v(L['give'],F)
            if L['lead']: F[L['lead']]=s.v(('-',L['i'],'1'),F)
            s.stmts(L['body'],F)
            for _,a,b in L['extra']:
                if s.t(a,F): return s.v(b,F)
            i,c=s.v(L['step'],F),s.v(L['carry'],F) if L['c'] else None
    def stmts(s,B,F):
        for x in B:
            if x[0]=='let': F[x[1]]=s.v(x[2],F)
            if x[0]=='ret' and s.t(x[1],F): raise Ret(s.v(x[2],F))
            if x[0]=='loop': F[x[1]]=s.loop(x[2],F,False)
            if x[0]=='use':
                k=F[x[2]]
                if k>=s.n and not x[1]: raise Undefined(x)
def bad(L):
    P=[0,1,2,3,TOP,TOP-1]
    for ln in (0,1,2,3):
        for n,m in itertools.product(P,repeat=2):
            try: Run(ln).loop(L,dict(n=n,m=m),True)
            except (Stop,Ret): pass
            except Undefined as e: return ln,n,m,str(e)
def answers(L):
    o=[]
    for ln in (0,1,2,3):
        for n,m in itertools.product((0,1,2,3,TOP),repeat=2):
            try: o.append((ln,n,m,Run(ln).loop(L,dict(n=n,m=m),True)))
            except Ret as e: o.append((ln,n,m,e.args[0]))
            except Stop: pass
    return o
def check(c,p):
    r=subprocess.run([c,'--check',str(p)],capture_output=True,text=True); m=re.search(r'error\(\w+\)\[([A-Z0-9-]+)\]',r.stdout+r.stderr)
    return 'accepted' if r.returncode==0 else m[1] if m else f'exit {r.returncode}'
def native(comp,js):
    def one(k):
        w=pathlib.Path(tempfile.mkdtemp()); src=''; o=['#include "lib.h"','#include <stdio.h>','#include <stdlib.h>','int main(void){int bad=0;']; n=0
        for i,L,t in js[k:k+25]:
            src+='export(c) '+t.replace('fn f(',f'fn f{i}(').replace('fn f%d(s:'%i,'fn f%d(nonnull s:'%i)
            for ln,a,b,v in answers(L): o.append(f'{{uint8_t*p=calloc({ln}+!{ln},1);if(f{i}(p,{ln},{a}ULL,{b}ULL)!={v}ULL){{bad++;puts("f{i} {ln} {a} {b}");}}free(p);}}'); n+=1
        (w/'p.nl').write_text(src); r=subprocess.run([comp,'--emit-c-library',str(w/'lib'),str(w/'p.nl')],capture_output=True,text=True)
        if r.returncode: return 0,'no C: '+(r.stdout+r.stderr)[:300]
        (w/'m.c').write_text('\n'.join(o+['return bad!=0;}'])); r=subprocess.run(['cc','-std=c17','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(w),str(w/'m.c'),str(w/'lib.c'),'-o',str(w/'x')],capture_output=True,text=True)
        if r.returncode: return 0,'cc: '+r.stderr[:300]
        r=subprocess.run([str(w/'x')],capture_output=True,text=True); return n,(r.stdout+r.stderr)[:400] if r.returncode else ''
    with ThreadPoolExecutor(2) as ex: q=list(ex.map(one,range(0,len(js),25)))
    print('native runs',sum(a for a,_ in q),'files',len(q),'not right',[b for _,b in q if b][:4])
def main():
    comp,seed,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); base=sys.argv[4] if len(sys.argv)>4 else None
    r=random.Random(seed); d=pathlib.Path(tempfile.mkdtemp()); js=[]
    for i in range(n):
        L=G(r).loop(['n','m'],r.choice((1,1,2))); js.append((i,L,'fn f(s: span<write,u8>, n: usize, m: usize) -> usize {\n    '+show(L,'    ','outer')+'\n}\n'))
    def one(j):
        p=d/f'{j[0]}.nl'; p.write_text(j[2]); a=check(comp,p); b=check(base,p) if base else None; p.unlink(); return a,b
    stop=collections.Counter(); right=0; false=[]; lost=[]; acc=[]; miss=collections.defaultdict(list)
    with ThreadPoolExecutor(2) as ex:
        for (i,L,t),(a,b) in zip(js,ex.map(one,js)):
            stop[a]+=1; w=bad(L); right+=w is None
            if a=='accepted': (false.append((i,w,t)) if w else acc.append((i,L,t)))
            elif w is None: miss[a].append(t); b=='accepted' and lost.append((i,a,t))
    print('seed',seed,n,'programs, right for every argument tried',right,'| accepted',stop['accepted'],'| FALSE',len(false),'| lost',len(lost)); print(dict(stop)); print('right but refused',{k:len(v) for k,v in miss.items()})
    native(comp,acc)
    for x in false[:3]: print('FALSE',*x)
    for x in lost[:2]: print('LOST',*x)
    for k,v in miss.items():
        print('SHORTEST',k); print(min(v,key=len))
main()
