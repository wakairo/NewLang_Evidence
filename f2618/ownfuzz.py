"""持ち主を持つstructの欄を貸す、書く、移す、終わらせる、借りた直和の中身の欄を書く、の乱数（PR 2618）。
python3 ownfuzz.py newlangc 種 本数 [基準]。受理した物だけ、引き算などの前に assert を足した版をCにして、ASanとUBSanと漏れの検査つきで動かす。
壊れたら !!!。危ない書き方（移した後に使う、直和を書き換えた後に古い ref を使う、返し忘れる）をわざと混ぜる"""
import sys,random,re,subprocess,tempfile,pathlib,collections
from concurrent.futures import ProcessPoolExecutor
D='''struct I { u: usize, v: usize }
struct B { @OWN@, n: usize, k: I, f: bool }
sum S { E, P(I), Q(usize) }
'''
class G:
    def __init__(s,r): s.r=r; s.own='heap'; s.c=0; s.bug=[]
    def n(s,p='x'): s.c+=1; return f'{p}{s.c}'
    def p(s,x): return s.r.random()<x
    def e(s,V): return s.r.choice(V) if s.p(.7) else f'usize({s.r.choice([0,1,2,3,7])})'
    def risk(s,V,c,x): z=s.n(); V.append(z); return f'let {z} = @[{c}|{x}@];'
    def cmp(s,V): return f'{s.e(V)} {s.r.choice(["<","<=","==",">"])} {s.e(V)}'
    # 場所：書く文と読む式。kind は 'own'（局所の持ち主）、'ref'（B への ref）
    def put(s,o,V,f=None):
        f=f or s.r.choice(['n','n','u','v','k','f']); e=s.e(V); own=o[0]=='own'
        if f=='n':
            if s.p(.2): z=s.n(); t=f'let {z} = '+(f'loan_write({o[1]}@n) {{ |r| replace(r, {e}) }};' if own else f'replace({o[1]}@n, {e});'); V.append(z); return t
            if s.p(.2): z=s.n(); t=f'let {z} = '+(f'loan_write({o[1]}@n) {{ |r| wn(r, {e}) }};' if own else f'{{ let r = {o[1]}@n; wn(r, {e}) }};'); V.append(z); return t
            return f'loan_write({o[1]}@n) {{ |r| store(r, {e}) }};' if own else f'store({o[1]}@n, {e});'
        if f in 'uv':
            if s.p(.25): z=s.n(); t=f'let {z} = '+(f'loan_write({o[1]}@k) {{ |r| wi(r, {e}) }};' if own else f'{{ let r = {o[1]}@k; wi(r, {e}) }};'); V.append(z); return t
            return f'loan_write({o[1]}@k) {{ |r| store(r@{f}, {e}) }};' if own else f'{{ let r = {o[1]}@k; store(r@{f}, {e}) }};'
        if f=='k': v=f'I {{ u: {e}, v: {s.e(V)} }}'; return f'loan_write({o[1]}@k) {{ |r| store(r, {v}) }};' if own else f'store({o[1]}@k, {v});'
        return f'loan_write({o[1]}@f) {{ |r| store(r, {s.cmp(V)}) }};' if own else f'store({o[1]}@f, {s.cmp(V)});'
    def get(s,o,V,f=None):
        f=f or s.r.choice('nuv'); z=s.n(); V.append(z); own=o[0]=='own'
        if f=='n': return f'let {z} = '+(f'{o[1]}@n;' if own else f'read({o[1]}@n);')
        return f'let {z} = '+(f'{{ let t = {o[1]}@k; t@{f} }};' if own else f'{{ let t = {o[1]}@k; read(t@{f}) }};')
    def mut(s,o,q,V,d):
        """読んだ事実を崩しうる1文"""
        k=s.r.random()
        if k<.45 or not o: 
            if o: return s.put(o,V)
        if o and k<.6 and s.own=='heap': z=s.n(); V.append(z); return f'let {z} = '+(f'loan_write({o[1]}) {{ |r| wb(r, {s.e(V[:-1])}) }};' if o[0]=='own' else f'wb({o[1]}, {s.e(V[:-1])});')
        if o and k<.75 and d: W=list(V); return f'if ({s.cmp(V)}) {{ {s.put(o,W)} unit }} else {{ unit }};'
        if o and k<.85 and d: W=list(V); i=s.n('ix'); return f'loop ({i} = usize(0)) {{ if ({i} >= usize(2)) {{ break unit; }} else {{ unit }}; {s.put(o,W)} continue({i} + usize(1)); }};'
        if q: return s.setq(q,V)
        return 'unit;'
    def setq(s,q,V):
        v=s.r.choice(['S::E',f'S::Q({s.e(V)})',f'S::P(I {{ u: {s.e(V)}, v: {s.e(V)} }})'])
        if s.p(.3): z=s.n(); V.append(z); return f'let {z} = '+(f'loan_write({q[1]}) {{ |r| ws(r, {s.e(V[:-1])}) }};' if q[0]=='own' else f'ws({q[1]}, {s.e(V[:-1])});')
        return f'loan_write({q[1]}) {{ |r| store(r, {v}) }};' if q[0]=='own' else f'store({q[1]}, {v});'
    def st(s,o,q,V,d,top):
        r=s.r; k=r.random()
        if k<.01 and o[0]=='own': z=s.n(); return r.choice([f'let {z} = {o[1]}@d;',f'loan_read({o[1]}@d) {{ |r| unit }};',f'loan_write({o[1]}) {{ |r| let {z} = r@d; unit }};'])
        if k<.16: return s.put(o,V)
        if k<.24: return s.get(o,V)
        if k<.44:                                        # 確かめて、何かして、読み直して使う
            f=r.choice('nuv'); W=list(V); a=s.get(o,W,f); x=W[-1]; m=s.e(V); t=a+f' if ({x} {r.choice(["<","<","<="])} {m}) {{ '
            for _ in range(r.choice([0,1,1])): t+=s.mut(o,q,W,d)+' '
            g=s.get(o,W,f); y=W[-1]; return t+g+' '+s.risk(W,f'{y} <= {m}',f'{m} - {y}')+' unit } else { unit };'
        if k<.58 and s.own=='heap':                      # 要素
            z,i,j,w=s.n(),s.n(),s.n(),s.n('r'); rr=w if o[0]=='own' else o[1]; b=f'let s{z} = array_span({rr}@d); let {i} = read({rr}@n); if ({i} {r.choice(["<","<","<","<="])} len(s{z})) {{ '
            W=list(V)+[i]
            for _ in range(r.choice([0,1,1])): b+=s.mut(('ref',rr),None,W,d)+' '
            b+=f'let {j} = read({rr}@n); store(element(s{z}, {j}), u8(1)); '+r.choice(['unit',f'store({rr}@n, {i})'])+' } else { unit }'
            return f'loan_write({o[1]}) {{ |{w}| {b} }};' if o[0]=='own' else f'{{ {b} }};'
        if k<.72 and q:                                  # 借りた直和の中身
            w=s.n('q'); qq=w if q[0]=='own' else q[1]; t,p,y=s.n('t'),s.n('p'),s.n('t'); W=list(V)
            def arm(t,pre):
                b=pre; m=s.e(W); 
                if s.p(.3): b+=f'store({t}, {s.e(W)}); '
                b+=f'if (read({t}) < {m}) {{ '
                U=list(W)
                k=r.random()
                if k<.25: b+=s.setq(('ref',qq),U)+' '
                elif k<.45: b+=f'store({t}, {s.e(U)}); '
                elif k<.6 and pre: b+=f'store({p}, I {{ u: {s.e(U)}, v: {s.e(U)} }}); '
                elif k<.7 and pre: U.append(s.n()); b+=f'let {U[-1]} = wi({p}, {s.e(U[:-1])}); '
                elif k<.8: U.append(s.n()); b+=f'let {U[-1]} = wn({t}, {s.e(U[:-1])}); '
                elif k<.86 and o and o[0]=='own' and s.p(.5): b+=s.put(o,U)+' '
                z=s.n(); b+=f'let {z} = read({t}); '+s.risk(U,f'{z} <= {m}',f'{m} - {z}')+f' store({t}, {U[-1]}); unit }} else {{ unit }}'
                return b
            b=f'match {qq} {{ E => {{ unit }}, P({p}) => {{ {arm(t,f"let {t} = {p}@{r.choice("uv")}; ")} }}, Q({y}) => {{ {arm(y,"")} }}, }}'
            return f'loan_write({q[1]}) {{ |{w}| {b} }};' if q[0]=='own' else f'{b};'
        if k<.8 and q: return s.setq(q,V)
        if k<.9 and d: W=list(V); X=list(V); return f'if ({s.cmp(V)}) {{ {s.sts(o,q,W,d-1,1)} unit }} else {{ {s.sts(o,q,X,d-1,1) if s.p(.5) else ""} unit }};'
        if d: W=list(V); i=s.n('ix'); W.append(i); return f'loop ({i} = usize(0)) {{ if ({i} >= usize({r.choice([1,2,3])})) {{ break unit; }} else {{ unit }}; {s.sts(o,q,W,d-1,1)} continue({i} + usize(1)); }};'
        return s.get(o,V)
    def sts(s,o,q,V,d,n): return ' '.join(s.st(o,q,V,d,False) for _ in range(n))
    def end(s,b,ok=True):
        z=s.n(); t=f'let B {{ d: d{z}, '+(f's: s{z}, ' if s.own=='raw' else '')+f'n: n{z}, k: k{z}, f: f{z} }} = {b};'
        return t+(' '+{'heap':f'release_heap(d{z});','dom':f'finalize_domain(d{z});','raw':f'deallocate(d{z}, s{z});'}[s.own] if ok else '')
    def prog(s):
        r=s.r; s.own=r.choice(['heap','dom','dom','raw','raw']); T=D.replace('@OWN@',{'heap':'d: HeapArray<u8>','dom':'d: LifetimeDomain','raw':'d: Allocation, s: Storage'}[s.own])
        T+=f'fn wn(p: ref<write,usize>, x: usize) -> usize {{ {r.choice(["store(p, x); x","read(p)","if (x > usize(2)) { store(p, x); } else { unit }; read(p)","replace(p, x)"])} }}\n'
        T+=f'fn wi(p: ref<write,I>, x: usize) -> usize {{ {r.choice(["store(p@u, x); x","store(p@v, x); read(p@u)","let t = p@u; let y = read(t); store(p, I { u: x, v: y }); y","read(p@v)"])} }}\n'
        V=['x']; T+='' if s.own!='heap' else f'fn wb(r: ref<write,B>, x: usize) -> usize {{ {s.sts(("ref","r"),None,V,1,r.choice([1,1,2]))} {r.choice(V)} }}\n'
        V=['x']; T+=f'fn ws(r: ref<write,S>, x: usize) -> usize {{ {r.choice(["x","store(r, S::Q(x)); x","match r { E => { unit }, P(p) => { store(p@u, x) }, Q(t) => { store(t, x) }, }; x","if (x > usize(1)) { store(r, S::E); } else { unit }; usize(1)"])} }}\n'
        T+=f'fn id(b: B, x: usize) -> B {{ {s.put(("own","b"),["x"]) if s.p(.6) else ""} b }}\n'
        def lp():
            bad=s.p(.2); V=['x','i']; a=s.sts(('own','b'),None,V,0,r.choice([0,1])); e1=s.end('b',not(bad and s.p(.5))); e2=s.end('b')
            if bad: e1=r.choice(['',e1])
            kind=r.random()
            if kind<.4: return f'loop (i = usize(0)) {{ if (i < usize(3)) {{ {a} continue(i + usize(1)); }} else {{ let y = b@n; {e1} return y; }} }}'
            if kind<.8: return f'loop (i = usize(0)) {{ if (i == x) {{ {e1} return i; }} else {{ if (i < usize(3)) {{ {a} continue(i + usize(1)); }} else {{ {e2} return usize(9); }} }} }}'
            return f'let y = loop (i = usize(0)) {{ if (i == x) {{ {e1} return i; }} else {{ unit }}; if (i > usize(2)) {{ break i; }} else {{ unit }}; {a} continue(i + usize(1)); }}; {e2} y'
        T+=f'fn lp(b: B, x: usize) -> usize {{ {lp()} }}\n'
        V=['a','e']; b='b'; o='o'; t=''
        for _ in range(r.choice([2,3,4])):
            k=r.random()
            if k<.72: t+=s.st(('own',b),('own',o),V,1,True)+'\n    '
            else:
                c=s.n('b')
                if k<.8: t+=f'let {c} = {b};'
                elif k<.88: t+=f'let {c} = id({b}, {s.e(V)});'
                else:
                    i=s.n('ix'); y=s.n('y'); W=V+[i]; q=s.sts(('own',y),r.choice([None,('own',o)]),W,0,1)
                    t+=f'let {c} = loop ({y} = {b}, {i} = usize(0)) {{ if ({i} >= usize(2)) {{ break {y}; }} else {{ unit }}; {q} continue({y}, {i} + usize(1)); }};'
                t+='\n    '; b=b if s.p(.08) else c
            if s.p(.03): t+=s.end(b)+'\n    '
        z=s.n(); t+=f'let {z} = {b}@n; '; 
        t+=f'let {z}r = lp({b}, {s.e(V)});' if s.p(.5) else s.end(b,not s.p(.06))+f' let {z}r = {s.e(V)};'
        if s.p(.12): t+=f' let {z}s = {b}@n;' if s.p(.5) else f' {s.end(b)}'
        K=r.choice([0,1,2,3,8]); so=r.choice(['S::E','S::Q(a)','S::P(I { u: a, v: e })','S::Q(usize(1))'])
        op,ow={'heap':(f'match try_heap_array<u8>(usize({K})) {{ None => {{ usize(0) }}, Some(h) => {{','d: h'),'dom':('{ {','d: lifetime_domain()'),
          'raw':('match try_allocate_one<u32>() { None => { usize(0) }, Some(h) => { let OneBacking { allocation: h1, raw: h2 } = h;','d: h1, s: h2')}[s.own]
        T+=f'''export(c) fn go(a: usize, e: usize, c: bool) -> usize {{
  {op}
    let b = B {{ {ow}, n: {r.choice(["a","usize(0)","usize(1)"])}, k: I {{ u: a, v: usize(1) }}, f: c }}; let o = {"if (c) { "+so+" } else { S::E }" if s.p(.4) else so};
    {t}
    {z}r }}{'' if s.own=='dom' else ','} }}
}}
'''
        return T
M=re.compile(r'@\[([^|]*)\|(.*?)@\]')
MAIN='#include "x.h"\n#include <stdio.h>\nint main(void){size_t v[]={0,1,2,3,7,8,100,SIZE_MAX-1,SIZE_MAX};for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int c=0;c<2;c++){volatile size_t r=go(v[i],v[j],c);(void)r;}return 0;}'
def one(j):
    K,base,seed=j; return run(K,base,seed,G(random.Random(seed)).prog())
def run(K,base,seed,t):
    a=M.sub(r'\2',t); b=M.sub(r'{ assert(\1); \2 }',t)
    d=pathlib.Path(tempfile.mkdtemp()); (d/'a.nl').write_text(a); (d/'b.nl').write_text(b)
    q=subprocess.run([K,'--check',d/'a.nl'],capture_output=True,text=True); m=re.search(r'error\((\w+)\)\[([^\]]+)\]: (.*)',q.stderr); o='受理'; z=None
    if q.returncode: o=f'断る {m[2]}' if m else f'異常 {q.returncode} {q.stderr[:100]}'
    if m and m[1] not in('precision','semantic','unsupported'): o=f'断る（{m[1]}） {m[2]}'
    if base: z=subprocess.run([base,'--check',d/'a.nl'],capture_output=True).returncode
    if not q.returncode:
        for n in 'ab':
            c=subprocess.run([K,'--emit-c-library',d/n/'x' if (d/n).mkdir() is None else 0,d/f'{n}.nl'],capture_output=True,text=True)
            if c.returncode: o=f'!! {n} Cにならない '+c.stderr[:160]; break
            (d/n/'m.c').write_text(MAIN); c=subprocess.run(['gcc-14','-std=gnu17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d/n/'m.c',d/n/'x.c','-o',d/n/'m'],capture_output=True,text=True)
            if c.returncode: o='!! 組めない '+c.stderr[:200]; break
            c=subprocess.run([d/n/'m'],capture_output=True,text=True,timeout=60)
            if c.returncode: o='!!! 壊れる '+n+' '+(re.search(r'(ERROR|SUMMARY)[^\n]*|runtime error[^\n]*',c.stderr) or [c.stderr[:100]+f' 終了{c.returncode}'])[0][:160]; break
    subprocess.run(['rm','-rf',d]); return seed,o,z,a
def main(one):
    K,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); base=sys.argv[4] if len(sys.argv)>4 else None; c=collections.Counter(); g=0
    with ProcessPoolExecutor(4) as ex:
        for seed,o,z,t in ex.map(one,[(K,base,s+i) for i in range(n)],chunksize=10):
            c[o if not o.startswith('!!') else o[:12]]+=1
            if base: c['基準も通す']+=z==0; c['基準だけ通す']+=z==0 and o.startswith('断る')
            if o[0] in '!異' and g<4: g+=1; print(seed,o); print(t)
    for k,v in c.most_common(30): print(v,k)
if __name__=='__main__': main(one)
