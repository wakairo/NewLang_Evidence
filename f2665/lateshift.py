"""lateheap.py の続き：配列を場所に置いたまま、1周に1つずつずらす。長さは定数、実行時の数 n、関数の中の関係。python3 lateshift.py [-v] newlangc…"""
import sys,collections,re
from concurrent.futures import ThreadPoolExecutor
import run
from late import IDX
L=[]
J='struct J { n: usize, b: HeapArray<u8> }\nstruct Q { a: HeapArray<u8>, b: HeapArray<u8>, c: HeapArray<u8> }\n'
FN='''fn sw(w: ref<write, J>, h: HeapArray<u8>) -> HeapArray<u8> { replace(w@b, h) }
fn swm(w: ref<write, J>, h: HeapArray<u8>, c: bool) -> HeapArray<u8> { if (c) { replace(w@b, h) } else { h } }
fn swn(w: ref<write, J>, h: HeapArray<u8>, n: usize) -> HeapArray<u8> { store(w@n, n); replace(w@b, h) }
fn two(w: ref<write, J>, v: ref<write, J>, h: HeapArray<u8>) -> HeapArray<u8> { let o = replace(v@b, h); replace(w@b, o) }
fn rot(w: ref<write, Q>, h: HeapArray<u8>) -> HeapArray<u8> { let o = replace(w@c, h); let p = replace(w@b, o); replace(w@a, p) }
'''
def prog(body,call):
    D=''.join(l+'\n' for l in FN.split('\n') if l and re.search(r'\b'+l.split('(')[0][3:]+r'\(',body)); j=''.join(l+'\n' for l in J.split('\n') if l)
    return j+D+f'fn f(c: bool, d: bool, n: usize, m: usize) -> u8 {{ {body} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ let y0 = f(d, c, {call[0]}); f(c, d, {call[1]}) }}\nfn main() -> unit {{ unit }}\n'
def alloc(ns,body):
    for i in reversed(range(len(ns))): body=f'match try_heap_array<u8>({ns[i]}) {{ None => {{ '+''.join(f'release_heap(h{j}); ' for j in range(i))+f'u8(0) }}, Some(h{i}) => {{ {body} }}, }}'
    return body
def add(n,ok,body,call=('usize(3), usize(1)','usize(8), usize(1)')): L.append((n,'良' if ok else '悪',prog(body,call),n.split()[0]))
LEN={'定数':('usize(8)','usize(1)',lambda s:f'read(element({s}, usize(3)))'),'実行時':('n','m',lambda s:f'if (usize(0) < n) {{ read(element({s}, n - usize(1))) }} else {{ u8(0) }}'),'実行時と比べた後':('n','m',lambda s:f'if (usize(3) < n) {{ read(element({s}, usize(3))) }} else {{ u8(0) }}')}
BOX={'そのまま':(lambda i:f'h{i}',lambda x,z:f'loan_write({x}) {{ |w| replace(w, {z}) }}',lambda x,u:f'loan_read({x}) {{ |r| let s = array_span(r); {u("s")} }}',lambda x:f'release_heap({x}); '),
'欄':(lambda i:f'J {{ n: usize(0), b: h{i} }}',lambda x,z:f'loan_write({x}) {{ |w| replace(w@b, {z}) }}',lambda x,u:f'loan_read({x}) {{ |r| let s = array_span(r@b); {u("s")} }}',lambda x:f'let J {{ n: n{x}, b: b{x} }} = {x}; release_heap(b{x}); '),
'欄 関数':(lambda i:f'J {{ n: usize(0), b: h{i} }}',lambda x,z:f'loan_write({x}) {{ |w| sw(w, {z}) }}',lambda x,u:f'loan_read({x}) {{ |r| let s = array_span(r@b); {u("s")} }}',lambda x:f'let J {{ n: n{x}, b: b{x} }} = {x}; release_heap(b{x}); '),
'欄 関数の腕':(lambda i:f'J {{ n: usize(0), b: h{i} }}',lambda x,z:f'loan_write({x}) {{ |w| swm(w, {z}, d) }}',lambda x,u:f'loan_read({x}) {{ |r| let s = array_span(r@b); {u("s")} }}',lambda x:f'let J {{ n: n{x}, b: b{x} }} = {x}; release_heap(b{x}); ')}
# 欄の数と長さの関係：n は長さと同じ
REL=lambda x,u:f'loan_read({x}) {{ |r| let s = array_span(r@b); let k = read(r@n); if (usize(0) < k) {{ read(element(s, k - usize(1))) }} else {{ u8(0) }} }}'
for ln,(g,b,u) in LEN.items():
    for bx,(mk,rp,use,kill) in BOX.items():
        rel=lambda ok:None
        for ok in(True,False):
            z=g if ok else b; pre=f'{bx} {ln}'
            for w,body in (('if',f'if (c) {{ let o = {rp("x","h1")}; release_heap(o) }} else {{ release_heap(h1) }}; '),('if 両方','if (c) { let o = '+rp("x","h1")+'; release_heap(o) } else { let o = '+rp("x","h1")+'; release_heap(o) }; '),('まっすぐ',f'let o = {rp("x","h1")}; release_heap(o); '),
                ('match',f'let e = if (c) {{ Option<u8>::None }} else {{ Option<u8>::Some(u8(1)) }}; match e {{ None => {{ let o = {rp("x","h1")}; release_heap(o) }}, Some(z) => {{ release_heap(h1) }}, }}; '),('break',f'loop (i = u8(0)) {{ if (i >= u8(2)) {{ break release_heap(h1); }} else {{ unit }}; if (c) {{ let o = {rp("x","h1")}; break release_heap(o); }} else {{ unit }}; continue(i + u8(1)); }}; '),
                ('入れ子の if',f'if (c) {{ if (d) {{ let o = {rp("x","h1")}; release_heap(o) }} else {{ release_heap(h1) }} }} else {{ release_heap(h1) }}; ')):
                add(f'{pre} K0 {w}',ok,alloc([g,z],f'let x = {mk(0)}; {body}let o9 = {use("x",u)}; {kill("x")}o9'))
            fr=lambda s:f'match try_heap_array<u8>({g}) {{ None => {{ unit }}, Some(z) => {{ {s} }}, }}; '
            add(f'{pre} K0 くり返しの中の確保',ok,alloc([g],f'let x = {mk(0)}; loop (i = u8(0)) {{ if (i >= u8(3)) {{ break unit; }} else {{ unit }}; '+fr(f'let o = {rp("x","z")}; release_heap(o)').replace(g,z)+f'continue(i + u8(1)); }}; let o9 = {use("x",u)}; {kill("x")}o9'))
            add(f'{pre} K0 くり返しの中で使う',ok,alloc([g],f'let x = {mk(0)}; loop (i = u8(0)) {{ if (i >= u8(3)) {{ break unit; }} else {{ unit }}; let u = {use("x",u)}; '+fr(f'let o = {rp("x","z")}; release_heap(o)').replace(g,z)+f'continue(i + u8(1)); }}; {kill("x")}u8(1)'))
            for K in(1,2,3,5):
                ns=[g]*K+[z]; ini=''.join(f'let c{i} = {mk(i)}; ' for i in range(K+1))
                sh=f'let t{K} = {rp(f"c{K}","z")}; '+''.join(f'let t{i} = {rp(f"c{i}",f"t{i+1}")}; ' for i in range(K-1,-1,-1))+'release_heap(t0)'
                ks=''.join(kill(f'c{i}') for i in range(K+1))
                lp=lambda N,us='':f'loop (i = u8(0)) {{ if (i >= u8({N})) {{ break unit; }} else {{ unit }}; {us}'+fr(sh)+'continue(i + u8(1)); }; '
                add(f'{pre} K{K} 後',ok,alloc(ns,ini+lp(K)+f'let o9 = {use("c0",u)}; {ks}o9')); add(f'{pre} K{K} 中',ok,alloc(ns,ini+lp(K+1,f'let u = {use("c0",u)}; ')+ks+'u8(1)'))
                inner=lp(1).replace('(i =','(j =').replace('i >=','j >=').replace('i + u8','j + u8'); add(f'{pre} K{K} 内側',ok,alloc(ns,ini+f'loop (i = u8(0)) {{ if (i >= u8({K+1})) {{ break unit; }} else {{ unit }}; let u = {use("c0",u)}; {inner}continue(i + u8(1)); }}; '+ks+'u8(1)'))
                if K>1:
                    m=''.join(f'let t{i} = {rp(f"c{i}",f"t{i+1}")}; ' for i in range(K-1,-1,-1))
                    add(f'{pre} K{K} 逆回り',ok,alloc(ns,ini+f'loop (i = u8(0)) {{ if (i >= u8(1)) {{ break unit; }} else {{ unit }}; '+fr(f'let s0 = {rp("c0","z")}; '+''.join(f'let s{i} = {rp(f"c{i}",f"s{i-1}")}; ' for i in range(1,K+1))+f'let q = {rp("c0",f"s{K}")}; release_heap(q)')+'continue(i + u8(1)); }; '+f'let o9 = {use("c0",u)}; {ks}o9'))
# 長さの数を欄に持つ
for ok in(True,False):
    z='n' if ok else 'm'; kill=lambda x:f'let J {{ n: n{x}, b: b{x} }} = {x}; release_heap(b{x}); '; fx='loan_write(x) { |w| %s }'
    for w,b in (('if 配列だけ替える','if (c) { let o = loan_write(x) { |w| replace(w@b, h1) }; release_heap(o) } else { release_heap(h1) }; '),('if 関数','if (c) { let o = loan_write(x) { |w| sw(w, h1) }; release_heap(o) } else { release_heap(h1) }; '),('まっすぐ','let o = loan_write(x) { |w| sw(w, h1) }; release_heap(o); '),('両方替える','if (c) { let o = loan_write(x) { |w| swn(w, h1, n) }; release_heap(o) } else { release_heap(h1) }; '),('数だけ替える',f'release_heap(h1); if (c) {{ loan_write(x) {{ |w| store(w@n, {z if ok else "n + usize(1)" if 0 else "usize(200)"}) }}; }} else {{ unit }}; ')):
        add(f'関係 {w}',ok,alloc(['n',z if '数だけ' not in w else 'n'],f'let x = J {{ n: n, b: h0 }}; {b}let o9 = {REL("x",0)}; {kill("x")}o9'))
    for K in(1,2,3):
        sh=f'let t{K} = loan_write(c{K}) {{ |w| swn(w, z, n) }}; '+''.join(f'let g{i} = loan_read(c{i+1}) {{ |r| read(r@n) }}; ' for i in range(0))+''.join(f'let t{i} = loan_write(c{i}) {{ |w| sw(w, t{i+1}) }}; ' for i in range(K-1,-1,-1))+'release_heap(t0)'
        add(f'関係 鎖 K{K}',ok,alloc(['n']*K+[z],''.join(f'let c{i} = J {{ n: {"n" if i<K else z}, b: h{i} }}; ' for i in range(K+1))+f'loop (i = u8(0)) {{ if (i >= u8({K})) {{ break unit; }} else {{ unit }}; match try_heap_array<u8>(n) {{ None => {{ unit }}, Some(z) => {{ {sh} }}, }}; continue(i + u8(1)); }}; let o9 = {REL("c0",0)}; '+''.join(kill(f'c{i}') for i in range(K+1))+'o9'))
    for N in(1,2,3,4):
        for ln,(g,b,u) in LEN.items():
            z2=g if ok else b
            for w,step in (('関数','let o = loan_write(x) { |w| rot(w, z) }; release_heap(o)'),('その場','let o = loan_write(x) { |w| let a = replace(w@c, z); let b = replace(w@b, a); replace(w@a, b) }; release_heap(o)')):
                add(f'1つの struct {ln} {w} {N}周',ok,alloc([g,g,z2],f'let x = Q {{ a: h0, b: h1, c: h2 }}; loop (i = u8(0)) {{ if (i >= u8({N})) {{ break unit; }} else {{ unit }}; let u = loan_read(x) {{ |r| let s = array_span(r@a); {u("s")} }}; match try_heap_array<u8>({g}) {{ None => {{ unit }}, Some(z) => {{ {step} }}, }}; continue(i + u8(1)); }}; let o9 = loan_read(x) {{ |r| let s = array_span(r@a); {u("s")} }}; let Q {{ a, b, c: e }} = x; release_heap(a); release_heap(b); release_heap(e); o9'))
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        dg=collections.defaultdict(list); bad=collections.Counter(); print('##',k,len(L)); by=collections.defaultdict(collections.Counter)
        for (n,ok,t,kd),(q,lb,g,r) in zip(L,R):
            f=''; by[kd][ok+('受理' if q==0 else '断る')]+=1
            if ok=='悪' and (q==0 or lb==0): f='誤受理 '+r[:4]
            elif r and r!='動いた': f='!!! '+r[:150]
            elif (q==0)!=(lb==0): f='食い違い'
            elif q not in(0,3) or 'INTERNAL' in g: f=f'異常 {q}'
            if f: bad[f]+=1; dg[f].append(n)
            if V: print(f,ok,n,q,lb,g)
            if q: dg[ok+' '+g].append(n)
        for a,b in by.items(): print('   ',a,dict(b))
        for a,b in sorted(dg.items()): print('  ',a,len(b),b[:60] if '誤' in a else b[:3])
