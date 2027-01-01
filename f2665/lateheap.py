"""late.py の HeapArray 版。長さ、長さと欄の関係、要素、直和と Option の中。3つ以上の配列を順に回す。python3 lateheap.py [-v] newlangc…"""
import sys,collections,re
from concurrent.futures import ThreadPoolExecutor
import run
from late import IDX
L=[]; SP='let s = array_span(h); '
EL=lambda i:f'loan_read(%s) {{ |h| {SP}read(element(s, usize({i}))) }}'
NEW=lambda i,n,b,done:f'match try_heap_array<u8>(usize({n})) {{ None => {{ {done} u8(0) }}, Some(h{i}) => {{ {b} }}, }}'
def put(x,v,i=0): return f'loan_write({x}) {{ |h| {SP}store(element(s, usize({i})), u8({v})) }}; '
DF='''fn id(a: XT) -> XT { a }
fn swp(w: ref<write, XT>, v: XT) -> XT { replace(w, v) }
fn drop(a: XT) -> unit { KILL }
'''
# 種類：(型の宣言, 型, h{i} から作る式, 良い長さ, 悪い長さ, 前の仕込み(i,良いか), 使う式(場所), 捨て方(値))
H='HeapArray<u8>'
KD={
'長さ':('',H,lambda i,ok:f'h{i}',8,1,lambda i,ok:'',lambda x:EL(3)%x,'release_heap(a);'),
'要素':('',H,lambda i,ok:f'h{i}',2,2,lambda i,ok:put(f'h{i}',1 if ok else 200),lambda x:'let v = '+EL(0)%x+'; '+IDX('v'),'release_heap(a);'),
'長さの比べ':('',H,lambda i,ok:f'h{i}',8,1,lambda i,ok:'',lambda x:f'loan_read({x}) {{ |h| {SP}let v = len(s); read(element(s, v - usize(2))) }}','release_heap(a);'),
'欄の長さ':('struct J { n: u8, b: HeapArray<u8> }\n','J',lambda i,ok:f'J {{ n: u8(1), b: h{i} }}',8,1,lambda i,ok:'',lambda x:f'loan_read({x}) {{ |r| let s = array_span(r@b); read(element(s, usize(3))) }}','let J { n, b } = a; release_heap(b);'),
'欄の数':('struct J { n: u8, b: HeapArray<u8> }\n','J',lambda i,ok:f'J {{ n: u8({1 if ok else 200}), b: h{i} }}',8,8,lambda i,ok:'',lambda x:f'let v = loan_read({x}) {{ |r| read(r@n) }}; '+IDX('v'),'let J { n, b } = a; release_heap(b);'),
'欄の数と長さ':('struct J { n: u8, b: HeapArray<u8> }\n','J',lambda i,ok:f'J {{ n: u8(7), b: h{i} }}',8,4,lambda i,ok:'',lambda x:f'loan_read({x}) {{ |r| let s = array_span(r@b); read(element(s, usize(read(r@n)))) }}','let J { n, b } = a; release_heap(b);'),
}
for k,(T,mk,use,kill) in {'Option の長さ':('Option<HeapArray<u8>>','Option<HeapArray<u8>>::Some(h%d)','None => {{ u8(0) }}, Some(h) => {{ let o = {u}; release_heap(h); o }},','match a { None => { unit }, Some(h) => { release_heap(h) }, }'),'直和の長さ':('Z','Z::Full(h%d)','Nil => {{ u8(0) }}, Full(h) => {{ let o = {u}; release_heap(h); o }},','match a { Nil => { unit }, Full(h) => { release_heap(h) }, }')}.items():
    KD[k]=('sum Z { Nil, Full(HeapArray<u8>), }\n' if T=='Z' else '',T,(lambda mk:lambda i,ok:mk%i)(mk),8,1,lambda i,ok:'',(lambda use:lambda x:f'match {x} {{ '+use.format(u=(EL(3)%'h').replace('|h|','|q|').replace('array_span(h)','array_span(q)'))+' }')(use),kill)
for kd,(dec,T,mk,gl,bl,prep,use,kill) in KD.items():
    end=kd in('Option の長さ','直和の長さ')
    def prog(K,ok,body,hs):
        "h0…hK と予備 hK+1。hK だけ悪い"
        b=''.join(prep(i,ok or i!=K) for i in range(hs))+body
        for i in reversed(range(hs)): b=NEW(i,gl if ok or i!=K else bl,b,''.join(f'release_heap(h{j}); ' for j in range(i)))
        D=''.join(l+'\n' for l in DF.replace('XT',T).replace('KILL',kill).split('\n') if l and re.search(r'\b'+l.split('(')[0][3:]+r'\(',b))
        return dec+D+f'fn f(c: bool, d: bool) -> u8 {{ {b} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ f(c, d) }}\nfn main() -> unit {{ unit }}\n'
    def add(n,ok,body,hs,K): L.append((f'{kd} {n}','良' if ok else '悪',prog(K,ok,body,hs),kd))
    fin=lambda x,rest:(f'let o = {use(x)}; ' if end else f'let o = {{ {use(x)} }}; drop({x}); ')+''.join(f'drop({r}); ' for r in rest)+'o'
    for ok in(True,False):
        x0=f'let x = {mk(0,True)}; let y = {mk(1,ok)}; '
        for n,b in (('if で入替え','if (c) { let o = loan_write(x) { |w| replace(w, y) }; drop(o) } else { drop(y) }; '),('if で関数が入替え','if (c) { let o = loan_write(x) { |w| swp(w, y) }; drop(o) } else { drop(y) }; '),('match で入替え','match (c) { _ => { unit }, };' if 0 else 'let e = if (c) { Option<u8>::None } else { Option<u8>::Some(u8(1)) }; match e { None => { let o = loan_write(x) { |w| replace(w, y) }; drop(o) }, Some(z) => { drop(y) }, }; '),
                    ('break で入替え','loop (i = u8(0)) { if (i >= u8(2)) { break drop(y); } else { unit }; if (c) { let o = loan_write(x) { |w| replace(w, y) }; break drop(o); } else { unit }; continue(i + u8(1)); }; ')):
            add('K0 '+n,ok,x0+b+fin('x',[]),2,1)
        add('K0 値を選ぶ',ok,x0+'let z = if (c) { drop(x); y } else { drop(y); x }; '+fin('z',[]),2,1); add('K0 関数で選ぶ',ok,x0+'let z = if (c) { drop(x); id(y) } else { drop(y); id(x) }; '+fin('z',[]),2,1)
        add('K0 break で運ぶ',ok,x0+'let z = loop (p = x, q = y, i = u8(0)) { if (i >= u8(2)) { drop(q); break p; } else { unit }; if (c) { drop(p); break q; } else { unit }; continue(p, q, i + u8(1)); }; '+fin('z',[]),2,1)
        for K in(1,2,3,5):
            vs=[f'c{i}' for i in range(K+1)]; ini=''.join(f'let c{i} = {mk(i,ok or i!=K)}; ' for i in range(K+1))+f'let sp = {mk(K+1,True)}; '
            for w,rp in (('replace','replace'),('関数','swp')):
                # c_K←予備、c_{K-1}←前のc_K …、c_0 の前の物が次の予備
                s='let t%d = loan_write(c%d) { |w| %s(w, s) }; '%(K,K,rp)+''.join('let t%d = loan_write(c%d) { |w| %s(w, t%d) }; '%(i,i,rp,i+1) for i in range(K-1,-1,-1))
                lp=lambda u:f'let se = loop (s = sp, i = u8(0)) {{ if (i >= u8({K})) {{ break s; }} else {{ unit }}; {u}{s} continue(t0, i + u8(1)); }}; '
                add(f'K{K} {w} 後',ok,ini+lp('')+fin('c0',vs[1:]+['se']),K+2,K)
                if not end: add(f'K{K} {w} 中',ok,ini+lp('').replace(f'i >= u8({K})',f'i >= u8({K+1})').replace('let t%d ='%K,f'let u = {{ {use("c0")} }}; let t{K} =',1)+''.join(f'drop({v}); ' for v in vs+['se'])+'u8(0)',K+2,K)
            pv=', '.join(f'p{i} = c{i}' for i in range(K+1)); nx=', '.join([f'p{i+1}' for i in range(K)]+['p0'])
            dr=''.join(f'drop(p{i}); ' for i in range(1,K+1)); i2=''.join(f'let c{i} = {mk(i,ok or i!=K)}; ' for i in range(K+1))
            add(f'K{K} 運ぶ 後',ok,i2+f'let z = loop ({pv}, i = u8(0)) {{ if (i >= u8({K})) {{ {dr}break p0; }} else {{ unit }}; continue({nx}, i + u8(1)); }}; '+fin('z',[]),K+1,K)
            add(f'K{K} 運ぶ 関数ごし',ok,i2+f'let z = loop ({pv}, i = u8(0)) {{ if (i >= u8({K})) {{ {dr}break p0; }} else {{ unit }}; continue({nx.replace("p1","id(p1)",1)}, i + u8(1)); }}; '+fin('z',[]),K+1,K)
            if not end: add(f'K{K} 運ぶ 中',ok,i2+f'loop ({pv}, i = u8(0)) {{ if (i >= u8({K+1})) {{ {dr}drop(p0); break unit; }} else {{ unit }}; let u = {{ {use("p0")} }}; continue({nx}, i + u8(1)); }}; u8(0)',K+1,K)
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        dg=collections.defaultdict(list); print('##',k,len(L)); by=collections.defaultdict(collections.Counter)
        for (n,ok,t,kd),(q,lb,g,r) in zip(L,R):
            f=''; by[kd][ok+('受理' if q==0 else '断る')]+=1
            if ok=='悪' and (q==0 or lb==0): f='!!! 誤受理 '+r[:60].replace('\n',' ')
            elif r and r!='動いた': f='!!! '+r[:150]
            elif (q==0)!=(lb==0): f='食い違い'
            elif q not in(0,3) or 'INTERNAL' in g: f=f'異常 {q}'
            if f or V: print(f,ok,n,q,lb,g)
            if q: dg[ok+' '+g].append(n)
        for a,b in by.items(): print('   ',a,dict(b))
        for a,b in sorted(dg.items()): print('  ',a,len(b),b[:4])
