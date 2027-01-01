"""#2670 と同じ種類の穴を探す。仮定してよい事実の種類 × 変わり方 × 届くまでの周の数。python3 late.py [-v] newlangc…
K=0 は、くり返し無しで1つの腕だけが変える形。悪い物は、届いた物を使うと範囲外など。対照は、最後に届く物も正しい。"""
import sys,collections,re
from concurrent.futures import ThreadPoolExecutor
import run
IDX=lambda o:f'{{ let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; loan_read(t) {{ |q| read(element(array_span(q), usize({o}))) }} }}'
# 「同」は、初めの値を全部1つの値の写しにする形
DEC='''struct P { a: u8, b: u8 }
struct PP { p: P, o: u8 }
sum O { N, S(u8), }
sum R { M, T(P), }
sum RR { MM, TT(R), }
'''
RD='loan_read(%s) { |r| read(r%s) }'; F=lambda x,f='':RD%(x,f)
MT=lambda x,a,b:f'match {F(x)} {{ N => {{ {a} }}, S(z) => {{ {b} }}, }}'
# 種類: (型, 良い値, 悪い値, 使う式)
KD={'数':('u8','u8(1)','u8(200)',lambda x:f'let v = {F(x)}; {IDX("v")}'),
'範囲':('u8','lim(qa)','qa',lambda x:f'let v = {F(x)}; {IDX("v")}'),
'0でない':('u8','nz(qa)','qa',lambda x:f'let v = {F(x)}; u8(10) / v'),
'0でない定数':('u8','u8(3)','u8(0)',lambda x:f'let v = {F(x)}; u8(10) / v'),
'符号つき':('i8','i8(3)','i8(-1)',lambda x:f'let v = {F(x)}; let w = if (v < i8(0)) {{ u8(200) }} else {{ u8(1) }}; {IDX("w")}'),
'真偽':('bool','true','false',lambda x:f'let v = {F(x)}; let w = if (v) {{ u8(1) }} else {{ u8(200) }}; {IDX("w")}'),
'札':('O','O::S(u8(1))','O::N',lambda x:'let w = '+MT(x,'u8(200)','u8(1)')+'; '+IDX('w')),'逆の札':('O','O::N','O::S(u8(1))',lambda x:'let w = '+MT(x,'u8(1)','u8(200)')+'; '+IDX('w')),
'中身':('O','O::S(u8(1))','O::S(u8(200))',lambda x:MT(x,'u8(1)',IDX('z'))),'中身 札も違う':('O','O::N','O::S(u8(200))',lambda x:MT(x,'u8(1)',IDX('z'))),
'欄':('P','P { a: u8(1), b: u8(2) }','P { a: u8(1), b: u8(200) }',lambda x:f'let v = {F(x,"@b")}; {IDX("v")}'),
'欄 全部読む':('P','P { a: u8(1), b: u8(2) }','P { a: u8(1), b: u8(200) }',lambda x:f'let P {{ a, b }} = {F(x)}; {IDX("b")}'),
'欄どうし':('P','ord(qa, qb)','P { a: qa, b: qb }',lambda x:f'let P {{ a, b }} = {F(x)}; b - a'),
'欄どうし 定数':('P','P { a: u8(1), b: u8(2) }','P { a: u8(2), b: u8(1) }',lambda x:f'let P {{ a, b }} = {F(x)}; b - a'),
'入れ子の欄':('PP','PP { p: P { a: u8(1), b: u8(2) }, o: u8(1) }','PP { p: P { a: u8(1), b: u8(200) }, o: u8(1) }',lambda x:f'let PP {{ p, o }} = {F(x)}; let P {{ a, b }} = p; {IDX("b")}'),
'直和の中の欄':('R','R::T(P { a: u8(1), b: u8(2) })','R::T(P { a: u8(1), b: u8(200) })',lambda x:f'match {F(x)} {{ M => {{ u8(1) }}, T(z) => {{ let P {{ a, b }} = z; {IDX("b")} }}, }}'),
'入れ子の直和':('RR','RR::TT(R::M)','RR::TT(R::T(P { a: u8(1), b: u8(2) }))',lambda x:f'let w = match {F(x)} {{ MM => {{ u8(1) }}, TT(y) => {{ match y {{ M => {{ u8(1) }}, T(z) => {{ u8(200) }}, }} }}, }}; {IDX("w")}'),
'配列の要素':('Array<u8,2>','Array<u8,2> { u8(1), u8(2) }','Array<u8,2> { u8(1), u8(200) }',lambda x:f'let v = loan_read({x}) {{ |r| read(element(array_span(r), usize(1))) }}; {IDX("v")}'),
'usize':('usize','usize(1)','usize(200)',lambda x:f'let v = {F(x)}; '+IDX('v').replace('usize(v)','v')),
'長さとの関係':('usize','usize(0)','usize(1)',lambda x:f'let v = {F(x)}; let w = if (v < usize(1)) {{ u8(1) }} else {{ u8(200) }}; {IDX("w")}'),
}
HELP='''fn lim(a: u8) -> u8 { if (a < u8(4)) { a } else { u8(0) } }
fn nz(a: u8) -> u8 { if (a == u8(0)) { u8(1) } else { a } }
fn ord(a: u8, b: u8) -> P { if (a < b) { P { a: a, b: b } } else { P { a: u8(0), b: u8(1) } } }
fn id(a: XT) -> XT { a }
fn put(w: ref<write, XT>, v: XT) -> unit { store(w, v); }
fn swp(w: ref<write, XT>, v: XT) -> XT { replace(w, v) }
fn mv(w: ref<write, XT>, r: ref<read, XT>) -> unit { store(w, read(r)); }
'''
L=[]
def prog(T,body):
    h=''.join(l+'\n' for l in HELP.replace('XT',T).split('\n') if l and re.search(r'\b'+l.split('(')[0][3:]+r'\(',body)); d=''.join(l+'\n' for l in DEC.split('\n') if l)
    return d+h+f'fn f(c: bool, d: bool, qa: u8, qb: u8, n: usize) -> u8 {{ {body} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ let y0 = f(c, d, u8(200), u8(3), usize(1)); let y1 = f(d, c, u8(0), u8(0), usize(1)); f(c, d, u8(3), u8(1), usize(1)) }}\nfn main() -> unit {{ unit }}\n'
for kd,(T,g,b,use) in KD.items():
    def add(n,ok,body): L.append((f'{kd} {n}','良' if ok else '悪',prog(T,body),kd,n.split()[0]))
    for ok in(True,False):
        z=g if ok else b
        for n,x in (('腕で置く',f'let x = {g}; if (c) {{ loan_write(x) {{ |w| store(w, {z}) }}; }} else {{ unit }}; '),('腕で入れ替える',f'let x = {g}; if (c) {{ let o = loan_write(x) {{ |w| replace(w, {z}) }}; unit }} else {{ unit }}; '),('腕で関数が置く',f'let x = {g}; if (c) {{ loan_write(x) {{ |w| put(w, {z}) }}; }} else {{ unit }}; '),
          ('match の腕で置く',f'let x = {g}; let e = if (c) {{ O::N }} else {{ O::S(u8(1)) }}; match e {{ N => {{ loan_write(x) {{ |w| store(w, {z}) }}; }}, S(u) => {{ unit }}, }}; '),('短絡',f'let x = {g}; let e = c && {{ loan_write(x) {{ |w| store(w, {z}) }}; d }}; '),
          ('値を選ぶ',f'let x = if (c) {{ {z} }} else {{ {g} }}; '),('関数で選ぶ',f'let x = if (c) {{ id({z}) }} else {{ id({g}) }}; '),
          ('break で運ぶ',f'let x = loop (i = u8(0)) {{ if (i >= u8(3)) {{ break {g}; }} else {{ unit }}; if (c) {{ break {z}; }} else {{ unit }}; continue(i + u8(1)); }}; '),('くり返しの中で置いて break',f'let x = {g}; loop (i = u8(0)) {{ if (i >= u8(3)) {{ break unit; }} else {{ unit }}; if (c) {{ loan_write(x) {{ |w| store(w, {z}) }}; break unit; }} else {{ unit }}; continue(i + u8(1)); }}; ')):
            add('K0 '+n,ok,x+use('x'))
        for K,SAME in((1,0),(2,0),(3,0),(5,0),(1,1),(2,1),(3,1),(5,1)):
            vs=[f'c{i}' for i in range(K)]; ini=''.join(f'let {v} = {"g9" if SAME else g}; ' for v in vs)+f'let c{K} = {z}; '; ini=(f'let g9 = {g}; ' if SAME else '')+ini; lp=lambda st:f'loop (i = u8(0)) {{ if (i >= u8({K+1})) {{ break unit; }} else {{ unit }}; {st} continue(i + u8(1)); }}; '
            W={'store':lambda i:f'let g{i} = {F(f"c{i+1}")}; loan_write(c{i}) {{ |w| store(w, g{i}) }}; ','replace':lambda i:f'let g{i} = {F(f"c{i+1}")}; let o{i} = loan_write(c{i}) {{ |w| replace(w, g{i}) }}; ','put':lambda i:f'let g{i} = {F(f"c{i+1}")}; loan_write(c{i}) {{ |w| put(w, g{i}) }}; ','id':lambda i:f'let g{i} = id({F(f"c{i+1}")}); loan_write(c{i}) {{ |w| store(w, g{i}) }}; ',
               'mv':lambda i:f'loan_write(c{i}) {{ |w| loan_read(c{i+1}) {{ |r| mv(w, r) }} }}; ','腕':lambda i:f'if (d) {{ let g{i} = {F(f"c{i+1}")}; loan_write(c{i}) {{ |w| store(w, g{i}) }}; }} else {{ unit }}; '}
            U='let u = { '+use('c0')+' }; '
            for w,st in W.items():
                s=''.join(st(i) for i in range(K)); add(f'K{K}{SAME*"同"} {w} 後',ok,ini+lp(s)+use('c0')); add(f'K{K}{SAME*"同"} {w} 中',ok,ini+lp(U+s)+'u8(0)')
            s=''.join(W['store'](i) for i in range(K)); add(f'K{K}{SAME*"同"} 内側のくり返し',ok,ini+lp(U+f'loop (j = u8(0)) {{ if (j >= u8(1)) {{ break unit; }} else {{ unit }}; {s} continue(j + u8(1)); }};')+'u8(0)')
            add(f'K{K}{SAME*"同"} 内側のくり返しだけ',ok,ini+lp(s.replace('c0','c0')+f'loop (j = u8(0)) {{ if (j >= u8(1)) {{ break unit; }} else {{ unit }}; {U} continue(j + u8(1)); }};')+'u8(0)')
            pv=', '.join(f'p{i} = {F(f"c{i}")}' for i in range(K+1)); nx=', '.join([f'p{i+1}' for i in range(K)]+[f'p{K}'])
            add(f'K{K}{SAME*"同"} 運ぶ 後',ok,ini+f'let x = loop ({pv}, i = u8(0)) {{ if (i >= u8({K+1})) {{ break p0; }} else {{ unit }}; continue({nx}, i + u8(1)); }}; '+use('x')); add(f'K{K}{SAME*"同"} 運ぶ 中',ok,ini+f'loop ({pv}, i = u8(0)) {{ if (i >= u8({K+1})) {{ break unit; }} else {{ unit }}; let x = p0; let u = {{ {use("x")} }}; continue({nx}, i + u8(1)); }}; u8(0)')
            add(f'K{K}{SAME*"同"} 運ぶ 関数ごし',ok,ini+f'loop ({pv}, i = u8(0)) {{ if (i >= u8({K+1})) {{ break unit; }} else {{ unit }}; let x = p0; let u = {{ {use("x")} }}; continue({", ".join([f"id(p{i+1})" for i in range(K)]+[f"p{K}"])}, i + u8(1)); }}; u8(0)')
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        c=collections.Counter(); dg=collections.defaultdict(list); print('##',k,len(L)); by=collections.defaultdict(collections.Counter)
        for (n,ok,t,kd,_),(q,lb,g,r) in zip(L,R):
            c[ok+('受理' if q==0 else '断る')]+=1; f=''; by[kd][ok+('受理' if q==0 else '断る')]+=1
            if ok=='悪' and (q==0 or lb==0): f='!!! 誤受理 '+r[:150]
            elif r and r!='動いた': f='!!! '+r[:150]
            elif (q==0)!=(lb==0): f='食い違い'
            elif q not in(0,3) or 'INTERNAL' in g: f=f'異常 {q}'
            if f or V: print(f,ok,n,q,lb,g)
            if q: dg[ok+' '+g].append(n)
        print(dict(c))
        for a,b in by.items(): print('   ',a,dict(b))
        for a,b in sorted(dg.items()): print('  ',a,len(b),b[:3])
