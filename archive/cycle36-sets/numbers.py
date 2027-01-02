#!/usr/bin/env python3
"""numbers.py NEWLANGC SEED PROGRAMS [--out DIR] [-v] -- random number programs with their true answers (#2704, prototype A), made before the prototype is seen.
Each program is a pure function of two u8/i8 and a bool (every input is tried: 131,072 of them) with helper functions, lets, ifs, asserts, / and %, conversions, short circuits. Half of the programs come from a second pass that puts an `if` in front of what can break, so that more of them are right.
The answer comes from a C mirror that computes in __int128, looks at each operation in the order of evaluation, and stops at the first that breaks: for each site (line, column of the operator or of the conversion's first letter) the first input that breaks it there, or none. An assert that stops is a stop, not a fault.
--out DIR writes N.nl and N.json (sites, claims about the result with their truth): a checker outside must say `breaks` exactly for the sites with an example, and the truth of every claim.
Without --out only the compiler is judged: accepted although a site breaks is a WRONG ACCEPTANCE; an accepted program is run on every input against the mirror."""
import collections,json,os,random,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
T={'u8':(0,255),'i8':(-128,127),'u16':(0,65535),'i16':(-32768,32767),'u32':(0,2**32-1),'i32':(-2**31,2**31-1),'u64':(0,2**64-1),'i64':(-2**63,2**63-1),'usize':(0,2**64-1)}
CT={**{t:t[0].replace('i','int').replace('u','uint')+t[1:]+'_t' for t in T if t!='usize'},'usize':'size_t','bool':'bool'}
I=lambda n:f'((__int128){n}LL)' if -2**62<n<2**62 else f'((__int128){n}ULL)' if n>0 else f'(-(__int128){-n}ULL)'
class G:
    """an expression is a list of pieces of Pank text with site marks in it, and a C text over __int128 that evaluates left to right"""
    def __init__(s,r): s.r=r; s.n=0; s.S=[]
    def fresh(s): s.n+=1; return f'x{s.n}'
    def site(s,kind): s.S.append(kind); return len(s.S)-1
    def atom(s,t,V):
        r=s.r; W=[v for v,u in V if u==t]
        if W and r.random()<.75: w=r.choice(W); return w,w
        if t=='bool': return r.choice([('true','1'),('false','0')])
        lo,hi=T[t]; n=r.choice([0,1,2,3,7,10,hi,hi-1,lo,lo+1,-1,-2,-5,100,r.randint(max(lo,-300),min(hi,300))]); n=max(lo,min(hi,n)); return f'{t}({n})',I(n)
    # returns pank, C statements (list), C value
    def num(s,t,V,d):
        r=s.r; k=r.random()
        if d<=0 or k<.12:
            U=[(v,u) for v,u in V if u!='bool']
            if any(u==t for _,u in U) or not U or r.random()<.3: p,c=s.atom(t,V); return p,[],c
            v,u=r.choice(U); return s.conv(t,v,[],v)
        if k<.62:
            o=r.choice('++--**/%'); p,A,a=s.num(t,V,d-1); q,B,b=s.num(t,V,d-1); i=s.site(o); x,y,z=s.fresh(),s.fresh(),s.fresh(); lo,hi=T[t]
            bad=f'{y}==0' if o in'/%' else '0'
            C=A+[f'__int128 {x}={a};']+B+[f'__int128 {y}={b};',f'if({bad})BREAK({i});',f'__int128 {z}={x}{o}{y};']
            if o!='%': C.append(f'if({z}<{I(lo)}||{z}>{I(hi)})BREAK({i});')
            return f'{wrap(p)} \x01{i}\x02{o} {wrap(q)}',C,z
        if k<.80:
            u=r.choice([u for u in T if u!=t]+['u8','i8']*2); 
            if u==t: u='i16' if t!='i16' else 'i8'
            return s.conv(t,*s.num(u,V,d-1))
        if k<.90: return s.cond(t,V,d)
        u=r.choice(list(s.F)) if s.F else None
        if not u: return s.num(t,V,d-1)
        if s.F[u][1]!=t: return s.conv(t,*s.call(u,V,d))
        return s.call(u,V,d)
    def call(s,u,V,d):
        r=s.r
        P=[]; C=[]; N=[]
        for a in s.F[u][0]: p,A,c=s.num(a,V,d-2); x=s.fresh(); P.append(p); C+=A+[f'__int128 {x}={c};']; N.append(x)
        x=s.fresh(); return f'{u}({", ".join(P)})',C+[f'__int128 {x}=m_{u}({",".join(N)}); if(stop)return 0;'],x
    def conv(s,t,p,A,a):
        i=s.site('conversion'); x=s.fresh(); lo,hi=T[t]; return f'\x01{i}\x02{t}({p})',A+[f'__int128 {x}={a};',f'if({x}<{I(lo)}||{x}>{I(hi)})BREAK({i});'],x
    def cond(s,t,V,d):
        p,A,a=s.bool(V,d-1); q,B,b=s.val(t,V,d-1,True); e,E,c=s.val(t,V,d-1,True); x=s.fresh()
        return f'if ({p}) {{ {q} }} else {{ {e} }}',A+[f'__int128 {x}; if({a}){{']+B+[f'{x}={b};}}else{{']+E+[f'{x}={c};}}'],x
    def bool(s,V,d):
        r=s.r; k=r.random()
        if d<=0 or k<.1: p,c=s.atom('bool',V); return p,[],c
        if k<.55:
            t=r.choice(['u8','i8','i8','u8','i16','u16','i32','u64','usize','i64','u32']); o=r.choice(['<','<=','>','>=','==','!=']); p,A,a=s.num(t,V,d-1); q,B,b=s.num(t,V,d-1); x,y=s.fresh(),s.fresh()
            return f'{wrap(p)} {o} {wrap(q)}',A+[f'__int128 {x}={a};']+B+[f'__int128 {y}={b};'],f'({x}{o}{y})'
        if k<.9:
            o=r.choice(['&&','||']); p,A,a=s.bool(V,d-1); q,B,b=s.bool(V,d-1); x=s.fresh()
            return f'{wrap(p)} {o} {wrap(q)}',A+[f'__int128 {x}={a}; if({"" if o=="&&" else "!"}{x}){{']+B+[f'{x}={b};}}'],x
        p,A,a=s.bool(V,d-1); return f'!{wrap(p)}',A,f'(!{a})'
    def val(s,t,V,d,block=False):
        """a block: lets, asserts, then the value"""
        V=list(V); P=''; C=[]
        for _ in range(s.r.choice([0,0,1] if block else [1,2,3])):
            if s.r.random()<.3:
                p,A,a=s.bool(V,min(d,2)); i=s.site('assert'); P+=f'\x01{i}\x02assert({p}); '; C+=A+[f'if(!{a})STOP({i});']
            else:
                u=s.r.choice(list(T)+['bool','u8','i8']); p,A,a=(s.bool if u=='bool' else s.num)(*((V,d) if u=='bool' else (u,V,d))); x='v'+s.fresh(); P+=f'let {x} = {p}; '; C+=A+[f'__int128 {x}={a};']; V.append((x,u))
        p,A,a=s.bool(V,d) if t=='bool' else s.num(t,V,d); return P+p,C+A,a
def wrap(p): return p if re.fullmatch(r'(\x01\d+\x02)?[a-z]\w*(\([^()]*\))?',p) else '{ '+p+' }'
def guarded(r,t,g):
    """a right-leaning body: the operands are compared before they are used"""
    a,b=r.sample(['a','b'],2); u=dict(a=g.A,b=g.B); k=r.randrange(6); ta,tb=u[a],u[b]; lo,hi=T[ta]; c=r.randint(1,11)
    def op(x,o,y): i=g.site(o); return f'{x} \x01{i}\x02{o} {y}',i
    def conv(t,x): i=g.site('conversion'); return f'\x01{i}\x02{t}({x})',i
    def chk(t,z,i): return f'if({z}<{I(T[t][0])}||{z}>{I(T[t][1])})BREAK({i});'
    slip=r.choice([0,0,1,-1])
    if k==0: p,i=op(a,'+',f'{ta}({c})'); K=hi-c+slip; K=min(K,hi); return f'if ({a} <= {ta}({K})) {{ {p} }} else {{ {a} }}',[f'__int128 z; if({a}<={K}){{z={a}+{c};{chk(ta,"z",i)}}}else z={a};'],'z',ta
    if k==1: p,i=op(a,'-',f'{ta}({c})'); K=max(lo,lo+c-slip); return f'if ({a} >= {ta}({K})) {{ {p} }} else {{ {a} }}',[f'__int128 z; if({a}>={K}){{z={a}-{c};{chk(ta,"z",i)}}}else z={a};'],'z',ta
    if k==2:
        o=r.choice('/%'); x,i1=conv('i16',a); y,i2=conv('i16',b); p,i=op(x,o,y); q=r.choice(['!=','>','>=']); return f'if ({b} {q} {tb}(0)) {{ {p} }} else {{ i16(0) }}',[f'__int128 z=0; if({b}{q}0){{ if({b}==0)BREAK({i}); z={a}{o}{b}; }}'],'z','i16'
    if k==3:
        w=r.choice([w for w in('u8','i8','u16','usize','i16') if w!=ta]); K=r.choice([0,-1,1]) if lo<0 else r.choice([126,127,128]); p,i=conv(w,a); q='>=' if lo<0 else '<='; return f'if ({a} {q} {ta}({K})) {{ {p} }} else {{ {w}(0) }}',[f'__int128 z=0; if({a}{q}{K}){{ z={a};{chk(w,"z",i)} }}'],'z',w
    if k==4:
        if ta!=tb: return guarded(r,t,g)
        p,i=op(a,'-',b); q=r.choice(['>=','>']); return f'if ({a} {q} {b}) {{ {p} }} else {{ {ta}(0) }}',[f'__int128 z=0; if({a}{q}{b}){{ z={a}-{b};{chk(ta,"z",i)} }}'],'z',ta
    j=g.site('/'); K=r.choice([0,1]); return f'if ({b} != {tb}({K}) && i16(100) \x01{j}\x02/ i16({b}) > i16({c})) {{ {a} }} else {{ {ta}(1) }}',[f'__int128 z=1; if({b}!={K}){{ if({b}==0)BREAK({j}); if(100/{b}>{c}) z={a}; }}'],'z',ta
def make(seed):
    r=random.Random(seed); g=G(r); g.F={}; g.A,g.B=r.choice([('u8','u8'),('i8','i8'),('u8','i8'),('i8','u8')]); N=''; M=''; H=[]
    for h in range(r.choice([0,1,1,2])):
        P=[r.choice(['u8','i8','i16','i32','u16']) for _ in range(r.choice([1,2]))]; t=r.choice(['u8','i8','i16','i32','usize']); V=[(f'p{j}',u) for j,u in enumerate(P)]; p,C,a=g.val(t,V,2)
        H.append((f'fn h{h}({", ".join(f"{v}: {u}" for v,u in V)}) -> {t} {{ {p} }}\n',f'static __int128 m_h{h}({",".join("__int128 "+v for v,_ in V)}){{{" ".join(C)} return {a};}}\n')); g.F[f'h{h}']=(P,t)
    V=[('a',g.A),('b',g.B),('c','bool')]
    if r.random()<.5: t=None; p,C,a,t=guarded(r,t,g)
    else: t=r.choice(list(T)); p,C,a=g.val(t,V,r.choice([2,3]))
    if 'h0(' not in p or 'h1(' not in p:
        use=p+''.join(H[1][0].split('{',1)[1] for _ in [0] if len(H)>1 and 'h1(' in p); H=[x for j,x in enumerate(H) if f'h{j}(' in use]
    N+=''.join(x[0] for x in H); M+=''.join(x[1] for x in H)
    N+=f'fn f(a: {g.A}, b: {g.B}, c: bool) -> {t} {{ {p} }}\nexport(c) fn go(a: {g.A}, b: {g.B}, c: bool) -> {t} {{ f(a, b, c) }}\n'; M+=f'static __int128 m_f(__int128 a,__int128 b,__int128 c){{{" ".join(C)} return {a};}}\n'
    sites=[]; L=[]; col=1; line=1; k=0
    for m in re.finditer(r'\x01(\d+)\x02|(.|\n)',N):
        if m[1]: sites.append((int(m[1]),line,col))
        elif m[2]=='\n': line+=1; col=1
        else: col+=1
    return re.sub(r'\x01\d+\x02','',N),M,g,t,{i:(l,c) for i,l,c in sites}
HEAD='#include <stdio.h>\n#include <stdint.h>\n#include <stdbool.h>\n#include <stddef.h>\nstatic int stop,why;\n#define BREAK(i) do{stop=1;why=i;return 0;}while(0)\n#define STOP(i) do{stop=2;why=i;return 0;}while(0)\n'
def one(seed):
    N,M,g,t,S=make(seed); n=len(g.S); A=T[g.A]; B=T[g.B]
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(N); q=subprocess.run([NL,'--check','a.nl'],cwd=d,capture_output=True,text=True); acc=q.returncode==0; err=(re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,''])[1]; lib=False
        if acc: lib=subprocess.run([NL,'--emit-c-library','l','a.nl'],cwd=d,capture_output=True).returncode==0
        open(d+'/m.c','w').write(HEAD+M+('#include "l.h"\n' if lib else '')+f'''int main(void){{ static int hit[{n+1}][4]; __int128 lo=0,hi=0; long ok=0,diff=0; for(int a={A[0]};a<={A[1]};a++)for(int b={B[0]};b<={B[1]};b++)for(int c=0;c<2;c++){{ stop=0; __int128 v=m_f(a,b,c); if(stop){{ if(!hit[why][0]){{hit[why][0]=stop;hit[why][1]=a;hit[why][2]=b;hit[why][3]=c;}} continue; }} if(!ok||v<lo)lo=v; if(!ok||v>hi)hi=v; ok++; {"if((__int128)go(a,b,c)!=v)diff++;" if lib else ""} }}
 printf("%ld %ld %lld %lld %llu %llu\\n",ok,diff,(long long)lo,(long long)hi,(unsigned long long)lo,(unsigned long long)hi); for(int i=0;i<{n};i++)printf("%d %d %d %d\\n",hit[i][0],hit[i][1],hit[i][2],hit[i][3]); return 0; }}''')
        q=subprocess.run(f'gcc -std=gnu17 -O1 -w m.c {"l*.c" if lib else ""} -o m && timeout 20 ./m',shell=True,cwd=d,capture_output=True,text=True)
        if q.returncode: return seed,'MIRROR '+(q.stderr[:300] or str(q.returncode)),N,None,acc,err,lib
    L=q.stdout.split('\n'); ok,diff,lo,hi,ulo,uhi=map(int,L[0].split()); H=[tuple(map(int,l.split())) for l in L[1:1+n]]
    if T[t][0]==0: lo,hi=ulo,uhi
    J=dict(seed=seed,inputs=[g.A,g.B,'bool'],result=t,sites=[dict(line=S[i][0],column=S[i][1],kind=g.S[i],breaks=h[0]==1,stops=h[0]==2,example=list(h[1:]) if h[0] else None) for i,h in enumerate(H) if i in S],returns=ok,claims=[dict(claim=f'result >= {lo}',true=True),dict(claim=f'result >= {lo+1}',true=False),dict(claim=f'result <= {hi}',true=True),dict(claim=f'result <= {hi-1}',true=False)] if ok else [])
    return seed,'differs' if diff else '',N,J,acc,err,lib
if __name__=='__main__':
    O=None; A=sys.argv[1:]; v='-v' in A; A=[a for a in A if a!='-v']
    if '--out' in A: i=A.index('--out'); O=A[i+1]; del A[i:i+2]; os.makedirs(O,exist_ok=True)
    NL=os.path.abspath(A[0]); s0,n=int(A[1]),int(A[2]); R=collections.Counter(); X={}
    with ThreadPoolExecutor(4) as P:
        for s,w,N,J,acc,err,lib in P.map(one,range(s0,s0+n)):
            if J is None: k=w.split(':')[0][:40]
            else:
                bad=any(x['breaks'] for x in J['sites']); k=('WRONG ACCEPTED' if bad else 'accepted, right'+(', RUNS DIFFERENTLY' if w else '')+('' if lib else ', no C')) if acc else ('refused, some site breaks' if bad else 'refused, though right: '+err)
                if acc and bad or not acc and err not in('INTEGER-ARITHMETIC-PRECISION','NUMERIC-CONVERSION-PRECISION','INTEGER-ARITHMETIC-RANGE','NUMERIC-CONVERSION-RANGE','PROOF-SEARCH-LIMIT',''): k+=' '+err
                if O: open(f'{O}/{s}.nl','w').write(N); json.dump(J,open(f'{O}/{s}.json','w'),indent=1)
                R['sites']+=len(J['sites']); R['sites that break']+=sum(x['breaks'] for x in J['sites'])
            R[k]+=1; X.setdefault(k,(s,N,w))
    for k,c in R.most_common(): print(c,k,f'(seed {X[k][0]})' if k in X else ''); v and k in X and k!='sites' and print(X[k][1],X[k][2])
