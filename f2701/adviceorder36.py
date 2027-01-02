"""証明が足りない時の案内を、受理されるまで機械で当て、動かした答えを、元の順の答え（Pythonでまねる）と比べる乱数（#2701）。
usage: adviceorder36.py newlangc 種 本数 [-w]"""
import sys,re,random,subprocess,tempfile,collections,os
from concurrent.futures import ThreadPoolExecutor
K=os.path.abspath(sys.argv[1])
BASE='''struct P { a: u8, b: u8 }
fn bump(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(2) }
fn tick(n: ref<write,u8>) -> u8 { let t = read(n); store(n, if (t < u8(200)) { t + u8(1) } else { u8(0) }); t }
fn two(a: u8, b: u8) -> u8 { b }
fn mk(a: u8) -> Option<u8> { if (a < u8(4)) { Option<u8>::None } else { Option<u8>::Some(a) } }
'''
class Ret(Exception): pass
class Stop(Exception): pass
class G:
    """式を作る。t は文、ops は (初め, 終わり, 演算の印の所)、st は文の初め"""
    def __init__(g,seed): g.r=random.Random(seed); g.t=''; g.ops=[]; g.st=[]; g.k=0
    def w(g,s): g.t+=s
    def name(g): g.k+=1; return g.r.choice(['part','count',f'l{g.k}',f'l{g.k}']) if g.r.random()<.15 else f'l{g.k}'
    def atom(g,V):
        x=g.r.random()
        if x<.3: c=g.r.randrange(0,9); g.w(f'u8({c})'); return lambda s:c
        if x<.55: g.w('read(n)'); return lambda s:s['n']
        if x<.7: g.w('p@a'); return lambda s:s['p@a']
        v=g.r.choice(V); g.w(v); return lambda s:s[v]
    def expr(g,V,d,lent=()):
        x=g.r.random(); R=g.r
        if d<=0 or x<.15: return g.atom(V)
        if x<.42:
            o=R.choice('+++--*/%'); b=len(g.t); l=g.operand(V,d-1); g.w(' '); at=len(g.t); g.w(o+' '); r=g.operand(V,d-1); g.ops.append([b,len(g.t),at])
            def f(s):
                a=l(s); c=r(s)
                if o in '/%':
                    if c==0: raise Stop
                    return a//c if o=='/' else a%c
                a={'+':a+c,'-':a-c,'*':a*c}[o]
                if not 0<=a<=255: raise Stop
                return a
            return f
        if x<.5:
            b=len(g.t); g.w('read('); q=len(g.t); g.w('element(a8, usize('); e=g.expr(V,d-1); g.w('))'); g.ops.append([q,len(g.t),q]); g.w(')')
            def f(s):
                i=e(s)
                if i>=8: raise Stop
                return i*3
            return f
        if x<.6:
            g.w('bump(n, '); e=g.expr(V,d-1); g.w(')')
            def f(s): s['n']=e(s); return 2
            return f
        if x<.65:
            g.w('tick(n)')
            def f(s): t=s['n']; s['n']=t+1 if t<200 else 0; return t
            return f
        if x<.75: g.w('two('); a=g.expr(V,d-1); g.w(', '); b=g.expr(V,d-1); g.w(')'); return lambda s:(a(s),b(s))[1]
        if x<.84: return g.block(V,d-1)
        if x<.93:
            g.w('if ('); c=g.cond(V,d-1); g.w(') '); a=g.block(V,d-1); g.w(' else '); b=g.block(V,d-1); return lambda s:a(s) if c(s) else b(s)
        v=g.name(); g.w('match mk('); e=g.expr(V,d-1); g.w(') { None => '); a=g.block(V,d-1); g.w(f', Some({v}) => '); b=g.block(V+[v],d-1); g.w(', }')
        def f(s):
            t=e(s)
            if t<4: return a(s)
            old=s.get(v); s[v]=t
            try: return b(s)
            finally: s[v]=old
        return f
    def operand(g,V,d):
        m=len(g.t),len(g.ops),len(g.st); f=g.expr(V,d)
        if re.match(r'[^{(]*$|\w+\(.*\)$|\{.*\}$',g.t[m[0]:],re.S) and not any(o[0]==m[0] and o[1]==len(g.t) and g.t[o[2]] in '+-*/%' for o in g.ops[m[1]:]) and not g.t[m[0]:].startswith(('if','match')): return f
        for o in g.ops[m[1]:]: o[0]+=2; o[1]+=2; o[2]+=2
        g.st[m[2]:]=[[x+2,y+2] for x,y in g.st[m[2]:]]; g.st.append([m[0]+2,len(g.t)+2]); g.t=g.t[:m[0]]+'{ '+g.t[m[0]:]+' }'; return f
    def cond(g,V,d):
        x=g.r.random()
        if x<.3 and d>0:
            o=g.r.choice(['&&','||']); a=g.cmp(V,d-1); g.w(f' {o} '); b=g.cmp(V,d-1); return (lambda s:a(s) and b(s)) if o=='&&' else (lambda s:a(s) or b(s))
        return g.cmp(V,d)
    def cmp(g,V,d): a=g.operand(V,d); o=g.r.choice(['<','>','==']); g.w(f' {o} '); b=g.operand(V,d); return lambda s:(lambda p,q:{'<':p<q,'>':p>q,'==':p==q}[o])(a(s),b(s))
    def block(g,V,d):
        g.w('{ '); S=[]; V=list(V)
        for _ in range(g.r.choice([0,0,1,1,2])):
            me=[len(g.t),0]; g.st.append(me); x=g.r.random()
            if x<.4:
                v=g.name()
                if v in V or f'let {v} ' in g.t: g.k+=1; v=f'l{g.k}'
                g.w(f'let {v} = '); e=g.expr(V,d); g.w('; '); V.append(v); S.append(lambda s,v=v,e=e:s.__setitem__(v,e(s)))
            elif x<.55: g.w('store(n, '); e=g.expr(V,d); g.w('); '); S.append(lambda s,e=e:s.__setitem__('n',e(s)))
            elif x<.8:
                q=g.r.choice(['v','p@a']); g.w(f'loan_write({q}) {{ |w| '); in_=[len(g.t),0]; g.st.append(in_); g.w('store(w, '); e=g.atomno([z for z in V if z!=q]); g.w(')'); in_[1]=len(g.t); g.w(' }; '); S.append(lambda s,q=q,e=e:s.__setitem__(q,e(s)))
            else:
                g.w('if ('); c=g.cond(V,d); g.w(') { '); in_=[len(g.t),0]; g.st.append(in_); g.w('return '); e=g.expr(V,d-1); in_[1]=len(g.t); g.w('; } else { unit }; ')
                def f(s,c=c,e=e):
                    if c(s): raise Ret(e(s))
                S.append(f)
            me[1]=len(g.t)
        me=[len(g.t),0]; g.st.append(me); e=g.expr(V,d); me[1]=len(g.t); g.w(' }')
        def f(s):
            for x in S: x(s)
            return e(s)
        return f
    def atomno(g,V): v=g.r.choice(V); g.w(v); return lambda s:s[v]
def lets(t):
    out=[]; i=0
    while (m:=re.match(r'let (\w+) = ',t[i:])):
        j=k=i+m.end(); d=0
        while d or t[k]!=';': d+=(t[k] in '{(')-(t[k] in '})'); k+=1
        out.append((m[1],t[j:k])); i=k+2
    return [x for x in out if x[0].startswith('part')]
VALS=[(5,x,y) for x in(0,1,3,4,7,11,100,255) for y in(0,2,6,200)]
MAIN='''#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
#include "x.h"
int main(void){const int X[]={0,1,3,4,7,11,100,255},Y[]={0,2,6,200};for(int i=0;i<8;i++)for(int j=0;j<4;j++){fflush(stdout);if(!fork()){uint8_t n=5;int r=start(&n,(uint8_t)X[i],(uint8_t)Y[j]);printf("%d,%d ",r,n);fflush(stdout);_exit(0);}int h;wait(&h);if(!WIFEXITED(h))printf("stop ");}return 0;}
'''
def one(seed):
    g=G(seed); g.w(BASE+'fn go(a8: span<read,u8>, n: ref<write,u8>, x: u8, y: u8) -> u8 { let v = y; let p = P { a: x, b: y }; '); run=g.block(['x','y','v'],3)
    t=g.t+' }\nexport(c) fn start(nonnull n: ref<write,u8>, x: u8, y: u8) -> u8 { let all = Array<u8,8>{'+', '.join(f'u8({3*i})' for i in range(8))+'}; loan_read(all) { |r| go(array_span(r), n, x, y) } }\nfn main() -> unit { unit }\n'
    ops,st=g.ops,g.st; src=t; strict=False; kinds=collections.Counter()
    with tempfile.TemporaryDirectory() as d:
        f=d+'/x.nl'
        for step in range(25):
            open(f,'w').write(t); q=subprocess.run([K,'--check',f],capture_output=True,text=True)
            if q.returncode==0: break
            m=re.match(r'[^\n]*?:(\d+):(\d+)-(\d+):(\d+): error\((\w+)\)\[([\w-]+)\]',q.stderr)
            if not m: return '？',seed,q.stderr[:300],t
            ls=t.split('\n'); at=sum(len(z)+1 for z in ls[:int(m[1])-1])+int(m[2])-1
            o=next((o for o in ops if o[2]==at),None); here=re.search(r'write in the place of this (operation|element and the call around it): (\{ .* \})( \(or a wider.*)?$',q.stderr,re.M); be=re.search(r'write before this statement: (.*?;)( \(or a wider[^)]*\))?( and use the new name here)?$',q.stderr,re.M)
            strict|='(or a wider bound' in q.stderr
            if not(here or be): return ('案内なし ' if step==0 else '途中で案内なし ')+m[6],seed
            if not o: return '場所が分からない '+m[6],seed
            a,b=o[0],o[1]; body=t[a:b]; ed=[]
            if here:
                if here[1]!='operation': a-=5; b+=1
                ed=[(a,b,here[2])]; kinds['その場']+=1
            else:
                kinds['文の前']+=1; s=max((z[0] for z in st if z[0]<=a and b<=z[1]),default=None)
                if s is None: return '文の初めが分からない',seed
                ed=[(s,s,be[1]+' ')]; pos=a
                for nm,val in lets(be[1]):
                    i=t.find(val,pos,b)
                    if i<0: return '名前の所が分からない',seed
                    ed.append((i,i+len(val),nm)); pos=i+len(val)
            for a,b,new in sorted(ed,reverse=True):
                D=len(new)-(b-a); t=t[:a]+new+t[b:]; no=[]
                for o in ops:
                    if b>a and a<=o[0] and o[1]<=b: continue
                    no.append([o[0]+D*(o[0]>=b),o[1]+D*(o[1]>=b and not(o[1]==b and a==b)),o[2]+D*(o[2]>=b)])
                ops=no; st=[[z+D*(z>=b),e+D*(e>=b)] for z,e in st if not(a<z and e<b)]
        else: return '25回で終わらない',seed
        q=subprocess.run([K,'--emit-c-library',d+'/x',f],capture_output=True,text=True)
        if q.returncode: return '!!! 受理されたのにCが出ない',seed,q.stderr[:300],t
        open(d+'/m.c','w').write(MAIN); q=subprocess.run(['gcc-14','-std=gnu17','-w','-O0','-fsanitize=undefined','-fno-sanitize-recover','-o',d+'/m',d+'/m.c',d+'/x.c'],capture_output=True,text=True)
        if q.returncode: return '!!! Cが組めない',seed,q.stderr[:300],t
        got=subprocess.run([d+'/m'],capture_output=True,text=True).stdout.split(); want=[]
        for n,x,y in VALS:
            s={'n':n,'x':x,'y':y,'v':y,'p@a':x}
            try: r=run(s); want.append(f"{r},{s['n']}")
            except Ret as z: want.append(f"{z.args[0]},{s['n']}")
            except Stop: want.append('stop')
        bad=[(v,w,h) for v,w,h in zip(VALS,want,got) if w!=h and not(strict and h=='stop')]
        if len(got)!=len(want) or bad: return '!!! 答えが違う',seed,str(bad[:4]),src+'\n----\n'+t
        return ('同じ（案内 '+('その場を含む' if kinds['その場'] else '文の前だけ' if kinds else '無し')+'）'),seed
if __name__=='__main__':
    a,n=int(sys.argv[2]),int(sys.argv[3])
    with ThreadPoolExecutor(4) as e: R=list(e.map(one,range(a,a+n)))
    print(collections.Counter(r[0] for r in R).most_common())
    for w in dict.fromkeys(r[0] for r in R):
        L=sorted((r for r in R if r[0]==w),key=lambda r:len(r[3]) if len(r)>3 else 0)
        if w[0]=='!' or w[0]=='？' or '-w' in sys.argv: print('==',w,[r[1] for r in L[:6]],*(L[0][2:] if len(L[0])>2 else ()),sep='\n')
