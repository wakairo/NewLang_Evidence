"""HeapArray をくり返しの仮引数で運ぶ形（#2688）の乱数。同じ処理を、くり返しと、書き下した形の2つで出す。正解は書き下した形で決める。
運ぶ物：裸、積 Buf { data, used }、積 Two { x, y, used }、裸2つ。周の中で、読む（確かめる、確かめない）、書く、取り替える（条件つき、関数で）、
2つを入れ替える、古い長さから次の数を作る、別の辺の数と配列を組む、別の配列を continue で渡す、途中でやめる、関数から戻る。
usage: heaploop35.py 種 本数 候補 [書き下しに使う版]   （show:種 で1本）
  くり返しが通り、書き下しが断られたら疑い（!!）。通った物は全部 ASan+UBSan で、条件4通りと確保の失敗12通りで動かし、2つの答えを比べる。"""
import sys,random,os,re,subprocess,tempfile,collections
ROUND=3
DEC='''struct Buf { data: HeapArray<u8>, used: usize }
struct Two { x: HeapArray<u8>, y: HeapArray<u8>, used: usize }
fn free1(b: HeapArray<u8>) -> unit { release_heap(b) }
fn freeb(b: Buf) -> unit { let Buf { data: q1, used: q2 } = b; release_heap(q1) }
fn freet(b: Two) -> unit { let Two { x: q1, y: q2, used: q3 } = b; release_heap(q1); release_heap(q2) }
fn putb(w: ref<write,Buf>, h: HeapArray<u8>) -> HeapArray<u8> { replace(w@data, h) }
fn same(b: Buf) -> Buf { b }
'''
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.n=0; s.kind=s.r.choice(['bare','bare2','buf','buf','two','two']); s.ret=s.r.random()<.25
    def k(s): s.n+=1; return s.n
    def L(s): return s.r.choice(['usize(8)','usize(8)','usize(8)','usize(4)','usize(4)','usize(1)','n'])
    # 木を作る。葉は ('c',…)＝continue、('b',…)＝break、('r',…)＝return
    def tree(s,E,N,V,left):
        """E: 名前→種類（今ある持ち主）、N: usize の名前、V: u8 の名前。返り値は (文, 葉 または 分岐)"""
        r=s.r; t=''; E=dict(E); N=list(N); V=list(V)
        for _ in range(r.randint(0,3)):
            n=s.k(); o=r.choice(list(E)); K=E[o]; f={'bare':'','buf':'@data','two':'@'+r.choice('xy')}[K]; a=r.random(); ix=r.choice(['usize(0)','usize(0)','usize(3)','usize(7)']+N*2)
            at=lambda m,b:f'let v{n} = loan_{m}({o}) {{ |s| {b} }}; '
            if a<.18: t+=at('read',f'read(element(array_span(s{f}), {ix}))'); V.append(f'v{n}')
            elif a<.36: t+=at('read',f'let p = array_span(s{f}); if ({ix} < len(p)) {{ read(element(p, {ix})) }} else {{ u8(0) }}'); V.append(f'v{n}')
            elif a<.46: t+=at('write',f'let p = array_span(s{f}); if ({ix} < len(p)) {{ store(element(p, {ix}), {r.choice(V+["u8(2)"])}); u8(1) }} else {{ u8(0) }}')
            elif a<.56: t+=at('read',f'len(array_span(s{f}))'); N.append(f'v{n}')
            elif a<.64 and len(N): x=r.choice(N); t+=f'let m{n} = if ({x} > usize(0) && {x} < usize(99)) {{ {x} - usize(1) }} else {{ {r.choice(["usize(0)","usize(0)","usize(3)"])} }}; '; N.append(f'm{n}')
            elif a<.80:
                if K=='buf' and r.random()<.4: q=f'putb(w, h{n})'
                else: q=f'replace(w{f}, h{n})'
                x=f'match try_heap_array<u8>({s.L()}) {{ None => {{ u8(0) }}, Some(h{n}) => {{ let o{n} = loan_write({o}) {{ |w| {q} }}; release_heap(o{n}); u8(1) }}, }}'
                t+=f'let v{n} = '+(x if r.random()<.5 else f'if ({r.choice("cd")}) {{ {x} }} else {{ u8(1) }}')+'; '
            elif a<.90:
                if K=='two':
                    m=f'q{n}x',f'q{n}y',f'q{n}u'; t+=f'let Two {{ x: {m[0]}, y: {m[1]}, used: {m[2]} }} = {o}; '; N.append(m[2]); y,x=(m[0],m[1]) if r.random()<.75 else (m[1],m[0])
                    u=r.choice(N+['usize(0)']); g=f'Two {{ x: {x}, y: {y}, used: {u} }}'; h=f'Two {{ x: {y}, y: {x}, used: {r.choice(N+["usize(0)"])} }}'
                    t+=f'let z{n} = '+(g if r.random()<.6 else f'if ({r.choice("cd")}) {{ {g} }} else {{ {h} }}')+'; '; del E[o]; E[f'z{n}']='two'
                elif K=='buf':
                    m=f'q{n}x',f'q{n}u'; t+=f'let Buf {{ data: {m[0]}, used: {m[1]} }} = {o}; '; N.append(m[1]); g=f'Buf {{ data: {m[0]}, used: {r.choice(N+["usize(0)"])} }}'
                    t+=f'let z{n} = '+(g if r.random()<.7 else f'same({g})')+'; '; del E[o]; E[f'z{n}']='buf'
                elif len(E)==2:
                    x,y=E; z=r.choice([(x,y),(y,x)]); t+=f'let z{n} = Two {{ x: {z[0]}, y: {z[1]}, used: {r.choice(N+["usize(0)"])} }}; let Two {{ x: z{n}x, y: z{n}y, used: z{n}u }} = z{n}; '; N.append(f'z{n}u'); E={f'z{n}x':'bare',f'z{n}y':'bare'}
            elif V: x=r.choice(V); t+=f'let a{n} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(0) }}; let v{n} = loan_read(a{n}) {{ |s| if ({x} < u8(4)) {{ read(element(array_span(s), usize({x}))) }} else {{ u8(0) }} }}; '; V.append(f'v{n}')
        a=r.random()
        if left and a<.35: return t,('if',r.choice('cd'),s.tree(E,N,V,left-1),s.tree(E,N,V,left-1))
        if left and a<.47 and N: x=r.choice(N); o=r.choice(list(E)); f={'bare':'','buf':'@data','two':'@x'}[E[o]]; n=s.k(); return t+f'let l{n} = loan_read({o}) {{ |s| len(array_span(s{f})) }}; ',('if',f'{x} < l{n}',s.tree(E,N,V,left-1),s.tree(E,N,V,left-1))
        if left and a<.72:   # 新しい配列を作って渡す
            n=s.k(); o=r.choice(list(E)); K=E[o]; F=dict(E); t2=''; M=list(N)
            if K=='bare': t2=f'release_heap({o}); '; del F[o]; F[f'h{n}']='bare'
            elif K=='buf': m=f'k{n}x',f'k{n}u'; t2=f'let Buf {{ data: {m[0]}, used: {m[1]} }} = {o}; release_heap({m[0]}); '; M.append(m[1]); t2+=f'let y{n} = Buf {{ data: h{n}, used: {r.choice(M)} }}; '; del F[o]; F[f'y{n}']='buf'
            else: m=f'k{n}x',f'k{n}y',f'k{n}u'; i=r.randrange(2); t2=f'let Two {{ x: {m[0]}, y: {m[1]}, used: {m[2]} }} = {o}; release_heap({m[i]}); '; M.append(m[2]); q=[f'h{n}',m[1-i]]; r.shuffle(q); t2+=f'let y{n} = Two {{ x: {q[0]}, y: {q[1]}, used: {r.choice(M)} }}; '; del F[o]; F[f'y{n}']='two'
            A=s.tree(E,N,V,0); B=s.tree(F,M,V,left-1); return t,('match',f'try_heap_array<u8>({s.L()})',f'h{n}',A,(t2+B[0],B[1]))
        if a<.88: 
            O=list(E); r.shuffle(O) if s.kind=='bare2' else 0
            return t,('c',O,E,r.choice(N+['usize(0)','usize(3)']))
        rel=''.join({'bare':'free1','buf':'freeb','two':'freet'}[E[o]]+f'({o}); ' for o in E)
        if r.random()<.04: rel=rel.split('; ',1)[1] if '; ' in rel else ''
        return t+rel,('r' if s.ret and r.random()<.5 else 'b',r.choice(V+['u8(1)']))
P={'bare':['b'],'bare2':['b','e'],'buf':['b'],'two':['b']}; KK={'bare':'bare','bare2':'bare','buf':'buf','two':'two'}; FR={'bare':'free1','buf':'freeb','two':'freet'}
def prog(seed,unroll):
    g=G(seed); ps=P[g.kind]; K=KK[g.kind]; T=g.tree({p:K for p in ps},['u'],[],g.r.randint(1,3))
    def ren(t,loop,d):
        s,l=t
        if not loop: s=tag(s,d); l=tuple(tag(x,d) if isinstance(x,str) and i else x for i,x in enumerate(l))
        if l[0]=='if': return s+f'if ({l[1]}) {{ {ren(l[2],loop,d)} }} else {{ {ren(l[3],loop,d)} }}'
        if l[0]=='match': return s+f'match {l[1]} {{ None => {{ {ren(l[3],loop,d)} }}, Some({l[2]}) => {{ {ren(l[4],loop,d)} }}, }}'
        if l[0]=='c':
            if loop: return s+f'continue({", ".join(l[1])}, {l[3]}, i + u8(1));'
            return s+nxt(l[1],l[3],d+1)
        if l[0]=='r': return s+f'return {l[1]};'
        return s+(f'break {l[1]};' if loop else l[1])
    end=''.join(f'{FR[K]}({p}); ' for p in ps)
    def tag(s,d): return re.sub(r'\b([ahklmoqvyz]\d+[xyu]?)\b',lambda m:f'{m[1]}_{d}',s)
    def nxt(args,u,d):
        return nx2([tag(a,d-1) if d else a for a in args],tag(u,d-1) if d else u,d)
    def nx2(args,u,d):
        b=''.join(f'let c{p}{d} = {a}; ' for p,a in zip(ps,args))+f'let cu{d} = {u}; '; inner=''.join(f'let {p} = c{p}{d}; ' for p in ps)+f'let u = cu{d}; '
        if d==ROUND: return b+'{ '+inner+end+'u8(1) }'
        return b+f'{{ {inner}{ren(T,False,d)} }}'
    init={'bare':'h1','buf':'Buf { data: h1, used: u0 }','two':'Two { x: h1, y: h2, used: u0 }'}[K]; I=[init] if len(ps)==1 else ['h1','h2']
    r=random.Random(seed^77); l1,l2=r.choice(['usize(8)','usize(8)','n','usize(4)']),r.choice(['usize(8)','usize(8)','n','usize(4)','usize(1)'])
    if unroll: core=nxt(I,'u0',0); core=f'let out = {{ {core} }}; out'
    else: core=f'let out = loop ({"".join(f"{p} = {a}, " for p,a in zip(ps,I))}u = u0, i = u8(0)) {{ if (i < u8({ROUND})) {{ {ren(T,True,0)} }} else {{ {end}break u8(1); }} }}; out'
    two=len(ps)==2 or K=='two'
    if two: core=f'match try_heap_array<u8>({l2}) {{ None => {{ free1(h1); u8(0) }}, Some(h2) => {{ {core} }}, }}'
    return DEC+f'export(c) fn go(c: bool, d: bool) -> u8 {{ let n = if (c) {{ usize(5) }} else {{ usize(9) }}; let u0 = {r.choice(["usize(0)","usize(3)","usize(7)","n"])}; match try_heap_array<u8>({l1}) {{ None => {{ u8(0) }}, Some(h1) => {{ {core} }}, }} }}\nfn main() -> unit {{ unit }}\n'
DRV=None
def build(k,t,d,nm):
    import run
    open(f'{d}/{nm}.nl','w').write(t); q=subprocess.run([k,'--check',f'{d}/{nm}.nl'],capture_output=True,text=True); l=subprocess.run([k,'--emit-c-library',f'{d}/{nm}',f'{d}/{nm}.nl'],capture_output=True,text=True)
    g=(q.stderr+l.stderr); code=g[g.find('[')+1:g.find(']')] if '[' in g else ''
    if q.returncode!=l.returncode: return q.returncode,'食い違い '+code,''
    if l.returncode: return q.returncode,code,''
    open(f'{d}/{nm}d.c','w').write(run.DRV.replace('#include "x.h"',f'#include "{nm}.h"').replace('(void)r;','printf("%u ",r);'))
    z=subprocess.run(['gcc-14','-O0','-g','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free',f'{nm}.c',f'{nm}d.c','-o',nm+'x'],cwd=d,capture_output=True,text=True)
    if z.returncode: return 0,'BADC',z.stderr[:200]
    e=subprocess.run([f'{d}/{nm}x'],capture_output=True,text=True,timeout=60); return 0,'' if e.returncode==0 else '壊れた',e.stdout if e.returncode==0 else (e.stdout[-60:]+e.stderr[:400])
def one(a):
    s,k,k2=a
    with tempfile.TemporaryDirectory() as d: return s,(build(k,prog(s,False),d,'a') if k else None),build(k2,prog(s,True),d,'b')
if __name__=='__main__':
    A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    if A[0].startswith('show:'): s=int(A[0][5:]); print(prog(s,False)); print(prog(s,True)); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    s0,n,k=int(A[0]),int(A[1]),A[2]; k2=(A+[k])[3]; C=collections.Counter(); B=collections.Counter(); LC=collections.Counter(); bad=[]; lost=[]
    with ThreadPoolExecutor(4) as ex:
        for s,a,b in ex.map(one,[(s0+i,k if k!='-' else None,k2) for i in range(n)]):
            B[b[1] or ('受理' if b[0]==0 else '?')]+=1
            if b[1] in('壊れた','BADC') or '食い違い' in b[1]: bad.append((s,'書き下し',b))
            if a is None: continue
            C[('くり返し '+('受理' if a[0]==0 else '断る'),'書き下し '+('受理' if b[0]==0 else '断る'))]+=1
            if a[1] in('壊れた','BADC') or '食い違い' in a[1]: bad.append((s,'くり返し',a))
            elif a[0]==0 and b[0]: bad.append((s,'!! くり返しだけ通る',b[1]))
            elif a[0]==0 and a[2]!=b[2]: bad.append((s,'答えが違う',a[2][:80],b[2][:80]))
            elif a[0] and b[0]==0: lost.append(s); LC[a[1]]+=1
    print('書き下し',B.most_common(20)); print(dict(C)); print('くり返しだけ断る',LC.most_common(12),lost[:10]); print('疑い',len(bad)); [print('  ',x) for x in bad[:20]]
