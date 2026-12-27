"""arithrand.py COMPILER SEED COUNT [BASE] : random guards before a sum, a difference, a product, a
quotient or a remainder. A program that the compiler accepts is evaluated over the whole range (8-bit
types, two arguments) or over corner values (the rest). A step without a value there is a false
acceptance. With BASE, a program that BASE accepts and COMPILER refuses is a lost one."""
import sys,random,subprocess,tempfile,pathlib,collections,itertools,re
from concurrent.futures import ThreadPoolExecutor
RANGE={'u8':(0,255),'i8':(-128,127),'u32':(0,2**32-1),'i32':(-2**31,2**31-1),'u64':(0,2**64-1),'i64':(-2**63,2**63-1),'usize':(0,2**64-1)}
class Undefined(Exception): pass
def step(op,a,b,lo,hi):
    if op in '/%':
        if b==0: raise Undefined
        q=abs(a)//abs(b)*(1 if (a<0)==(b<0) else -1)
        if op=='%': return a-q*b      # the least value % -1 is 0, unlike the quotient
        if not lo<=q<=hi: raise Undefined
        return q
    r=a+b if op=='+' else a-b if op=='-' else a*b
    if not lo<=r<=hi: raise Undefined
    return r
CMP={'<':lambda a,b:a<b,'<=':lambda a,b:a<=b,'>':lambda a,b:a>b,'>=':lambda a,b:a>=b,'==':lambda a,b:a==b,'!=':lambda a,b:a!=b}
class Gen:
    def __init__(s,r):
        s.r=r; s.t=r.choice(list(RANGE)); s.lo,s.hi=RANGE[s.t]; s.v=['x','y','z'][:r.choice((2,2,2,3))]
    def lit(s):
        return ('n',s.r.choice([0,0,1,2,s.hi,s.hi,s.lo,s.lo,s.hi//2,s.lo//2,10,-1 if s.lo else 3,s.hi-1]))
    def atom(s): return ('v',s.r.choice(s.v)) if s.r.random()<.75 else s.lit()
    def side(s):
        q=s.r.random()
        if q<.45: return s.atom()
        if q<.8: return (s.r.choice('-/-/+*'),s.lit(),('v',s.r.choice(s.v)))
        return (s.r.choice('+-*/%'),s.atom(),s.atom())
    def cmp(s): return (s.r.choice(list(CMP)),('v',s.r.choice(s.v)),s.side())
    def usual(s):                     # the usual test before an operation, sometimes a little wrong
        a,b=s.r.sample(s.v,2); A,B=('v',a),('v',b); w=s.r.random()<.35; H,L=('n',s.hi),('n',s.lo); op=s.r.choice('+-*/%')
        g=[]
        if op=='+': g=[('<',B,('n',0))]*(s.lo<0)+[('>' if not w else s.r.choice(['>=','<']),A,('-',H,B))]
        if op=='-': g=[('<',A,B)] if not s.lo else [('<',B,('n',0)),('<' if not w else '<=',A,('+',L,B))]
        if op=='*': g=[('<=',B,('n',0)),('<',A,('n',0 if not w else s.r.choice([-1 if s.lo else 0,0]))),('>' if not w else s.r.choice(['>=','!=']),A,('/',H,B))]
        if op in '/%': g=[('==',B,('n',0))]+[('==',B,('n',-1))]*(s.lo<0 and op=='/')
        if w and g and s.r.random()<.5: g.pop(s.r.randrange(len(g)))
        return g,(op,A,B)
    def body(s):
        out=[]; fin=None
        if s.r.random()<.7:
            g,fin=s.usual()
            if g:
                if s.r.random()<.6: out.append(g)
                else: out+= [[c] for c in g]
        for _ in range(s.r.choice((0,0,1,1,2)) if fin else s.r.choice((1,2,3))): out.insert(s.r.randint(0,len(out)),[s.cmp() for _ in range(s.r.choice((1,1,2)))])
        if s.r.random()<.25:          # a bound through a third value: x < y, y <= n
            a,b=s.r.sample(s.v,2); n=int(max(s.hi,1)**.5)+s.r.choice((-1,0,1)); out.append([('>=',('v',a),('v',b)),('>',('v',b),('n',n))]+[('<',('v',a),('n',0))]*(s.lo<0 and s.r.random()<.7)); fin=fin if s.r.random()<.4 and fin else ('*',('v',a),('v',b))
        fin=fin or (s.r.choice('+-*/%'),s.atom(),s.atom())
        if s.r.random()<.25: fin=(s.r.choice('+-*/%'),fin,s.atom())
        return out,fin
    def show(s,e,top=True):
        if e[0]=='v': return e[1]
        if e[0]=='n': return f'{s.t}({e[1]})'
        q=f'{s.show(e[1],False)} {e[0]} {s.show(e[2],False)}'; return q if top else '{ '+q+' }'
    def text(s,g,fin):
        o=[f'fn f({", ".join(f"{v}: {s.t}" for v in s.v)}) -> {s.t} {{']
        for c in g: o.append('    if ('+' || '.join(f'{s.show(a)} {op} {s.show(b,False)}' for op,a,b in c)+f') {{ return {s.t}(0); }} else {{ unit }};')
        return '\n'.join(o+['    '+s.show(fin),'}',''])
    def ev(s,e,env):
        if e[0]=='v': return env[e[1]]
        if e[0]=='n': return e[1]
        return step(e[0],s.ev(e[1],env),s.ev(e[2],env),s.lo,s.hi)
    def run(s,g,fin,env):
        for c in g:
            for op,a,b in c:
                if CMP[op](s.ev(a,env),s.ev(b,env)): return 0
        return s.ev(fin,env)
    def points(s):
        if s.hi-s.lo==255 and len(s.v)==2: return itertools.product(range(s.lo,s.hi+1),repeat=2)
        q=int(s.hi**.5); c={0,1,2,3,-1,-2,9,10,11,q,q-1,q+1,-q,-q-1,s.hi,s.hi-1,s.hi//2,s.hi//2+1,s.lo,s.lo+1,s.lo//2,s.lo//2-1,s.hi//3,s.hi//3+1,s.hi//10,s.hi//10+1}
        c=sorted(x for x in c if s.lo<=x<=s.hi); return itertools.product(c if len(s.v)==2 else c[::1],repeat=len(s.v))
    def bad(s,g,fin):
        for p in s.points():
            try: s.run(g,fin,dict(zip(s.v,p)))
            except Undefined: return p
def check(c,p):
    r=subprocess.run([c,'--check',str(p)],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',r.stdout+r.stderr)
    return 'accepted' if r.returncode==0 else m[1] if m else f'exit {r.returncode}'
CT=lambda t:'size_t' if t=='usize' else f'{"int" if t[0]=="i" else "uint"}{t[1:]}_t'
def native(comp,js):
    """The C of the accepted programs, 40 functions a file, against the evaluation, under UBSan."""
    def one(k):
        w=pathlib.Path(tempfile.mkdtemp()); src='';o=['#include "lib.h"','#include <stdio.h>','#include <stdint.h>','int main(void){int bad=0;']; runs=0
        for i,g,b,t in js[k:k+40]:
            src+='export(c) '+t.replace('fn f(',f'fn f{i}(')
            ps=list(g.points()); ps=random.Random(i).sample(ps,min(60,len(ps)))
            for p in ps:
                v=g.run(*b,dict(zip(g.v,p))); l=lambda x:'INT64_MIN' if x==-2**63 else f'{x}{"ULL" if x>=0 else "LL"}'
                o.append(f'if(f{i}({",".join(l(x) for x in p)})!=({CT(g.t)}){l(v)}){{bad++;puts("f{i} {p}");}}'); runs+=1
        (w/'p.nl').write_text(src); r=subprocess.run([comp,'--emit-c-library',str(w/'lib'),str(w/'p.nl')],capture_output=True,text=True)
        if r.returncode: return 0,'no C: '+(r.stdout+r.stderr)[:200]
        (w/'m.c').write_text('\n'.join(o+['return bad!=0;}']))
        r=subprocess.run(['cc','-std=c17','-w','-fsanitize=undefined','-fno-sanitize-recover=all','-I',str(w),str(w/'m.c'),str(w/'lib.c'),'-o',str(w/'x')],capture_output=True,text=True)
        if r.returncode: return 0,'cc: '+r.stderr[:300]
        r=subprocess.run([str(w/'x')],capture_output=True,text=True); return runs,(r.stdout+r.stderr)[:300] if r.returncode else ''
    with ThreadPoolExecutor(2) as ex: q=list(ex.map(one,range(0,len(js),40)))
    print('native runs',sum(a for a,_ in q),'files',len(q),'not right',[b for _,b in q if b][:4])
def main():
    comp,seed,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); base=sys.argv[4] if len(sys.argv)>4 else None
    d=pathlib.Path(tempfile.mkdtemp()); r=random.Random(seed); stop=collections.Counter(); ok=collections.Counter(); false=[]; lost=[]; gain=0; good=0; oldfalse=0
    def one(i,g,b,t):
        p=d/f'{i}.nl'; p.write_text(t); a=check(comp,p); q=check(base,p) if base else None; p.unlink(); return i,g,b,t,a,q
    js=[]; acc=[]
    for i in range(n):
        g=Gen(r); b=g.body(); js.append((i,g,b,g.text(*b)))
    with ThreadPoolExecutor(2) as ex:
        for i,g,b,t,a,q in ex.map(lambda j:one(*j),js):
            stop[a]+=1; w=g.bad(*b); good+=w is None
            if a=='accepted':
                ok[g.t,b[1][0]]+=1
                if w is not None: false.append((i,w,t))
                else: acc.append((i,g,b,t))
            if q=='accepted':
                if a!=q and w is None: lost.append((i,a,t))
                oldfalse+=w is not None
            elif base and a=='accepted': gain+=1
    print('seed',seed,n,'programs, defined at every point tried',good,'| accepted',stop['accepted'],'| new',gain,'| lost',len(lost),'| FALSE',len(false),'| false in base',oldfalse)
    print(dict(stop)); print({' '.join(k):v for k,v in sorted(ok.items())})
    native(comp,acc)
    for x in false[:4]: print('FALSE',*x)
    for x in lost[:4]: print('LOST',*x)
main()
