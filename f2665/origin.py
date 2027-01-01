"""「結果は引数のどれかの写し」（one_of、length_one_of）の印が嘘になる例を探す（#2596 の choose の要約）。
python3 origin.py newlangc：手書きの関数で、印と、生成したCの答えを比べる。印の無い物は「印なし」"""
import sys,json,subprocess,os,tempfile
from concurrent.futures import ThreadPoolExecutor
P='struct P { i: usize, j: usize }\nstruct Q { v: usize, w: u8 }\nfn wr(w: ref<write,usize>, v: usize) -> unit { store(w, v) }\nfn id(x: usize) -> usize { x }\nfn bump(w: ref<write,usize>) -> unit { let v = read(w); if (v < usize(1000)) { store(w, v + usize(1)) } else { unit } }\nfn two(x: ref<write,usize>, y: ref<write,usize>) -> unit { let t = replace(x, read(y)); store(y, t) }\nsum O { N, S(usize) }\n'
A='fn f(a: usize, b: usize, e: usize, c: bool, d: bool) -> usize { '
F={}
def t(n,b,pre=''): F[n]=P+pre+A+b+' }\n'
t('a か b','if (c) { a } else { b }')
t('書き換えた後','let x = a; loan_write(x) { |w| store(w, b) }; x')
t('片方だけ書き換えた後','let x = a; if (c) { loan_write(x) { |w| wr(w, b) } } else { unit }; x')
t('足して戻る場所','let x = a; loan_write(x) { |w| bump(w) }; x'); t('片方だけ足す','let x = a; if (c) { loan_write(x) { |w| bump(w) } } else { unit }; x')
t('定数を書く','let x = a; if (c) { loan_write(x) { |w| store(w, usize(77)) } } else { unit }; x'); t('定数を関数で書く','let x = a; if (c) { loan_write(x) { |w| wr(w, usize(77)) } } else { unit }; x')
t('入替え','let x = a; let y = b; loan_write(x) { |p| loan_write(y) { |q| two(p, q) } }; x'); t('条件つき入替え','let x = a; let y = b; if (c) { loan_write(x) { |p| loan_write(y) { |q| two(p, q) } } } else { unit }; y')
t('replace の前の値','let x = a; loan_write(x) { |w| replace(w, b) }')
t('配列 決まった番号','let x = Array<usize,3> { a, b, e }; loan_write(x) { |w| store(element(array_span(w), usize(1)), usize(77)) }; loan_read(x) { |r| read(element(array_span(r), usize(1))) }')
t('配列 実行時の番号へ定数','let x = Array<usize,3> { a, b, e }; let i = if (c) { usize(0) } else { usize(2) }; loan_write(x) { |w| store(element(array_span(w), i), usize(77)) }; loan_read(x) { |r| read(element(array_span(r), usize(0))) }')
t('配列 実行時の番号へ b','let x = Array<usize,3> { a, a, a }; let i = if (c) { usize(0) } else { usize(2) }; loan_write(x) { |w| store(element(array_span(w), i), b) }; loan_read(x) { |r| read(element(array_span(r), usize(0))) }')
t('配列 実行時の番号を読む','let x = Array<usize,3> { a, b, usize(77) }; let i = if (c) { usize(0) } else { usize(2) }; loan_read(x) { |r| read(element(array_span(r), i)) }')
t('配列 関数で書く','let x = Array<usize,3> { a, b, e }; let i = if (c) { usize(0) } else { usize(2) }; loan_write(x) { |w| wr(element(array_span(w), i), usize(77)) }; loan_read(x) { |r| read(element(array_span(r), usize(2))) }')
t('配列 くり返しで全部','let x = Array<usize,3> { a, a, a }; loop (i = usize(0)) { if (i < usize(3)) { loan_write(x) { |w| store(element(array_span(w), i), usize(77)) }; continue(i + usize(1)); } else { break unit; } }; loan_read(x) { |r| read(element(array_span(r), usize(1))) }')
t('配列 くり返しでbを','let x = Array<usize,3> { a, a, a }; loop (i = usize(0)) { if (i < usize(2)) { loan_write(x) { |w| store(element(array_span(w), i), b) }; continue(i + usize(1)); } else { break unit; } }; loan_read(x) { |r| read(element(array_span(r), usize(1))) }')
t('くり返しで場所に書く','let x = a; loop (i = usize(0)) { if (i < usize(3)) { loan_write(x) { |w| store(w, b) }; continue(i + usize(1)); } else { break unit; } }; x')
t('くり返しで足す','let x = a; loop (i = usize(0)) { if (i < usize(3)) { loan_write(x) { |w| bump(w) }; continue(i + usize(1)); } else { break unit; } }; x')
t('くり返しの仮引数 足す','loop (x = a, i = usize(0)) { if (i < usize(3)) { continue(if (x < usize(900)) { x + usize(1) } else { b }, i + usize(1)); } else { break x; } }')
t('同じ値と比べた後','let z = a / usize(2); if (z == b) { z } else { b }'); t('等しい後に合流','let z = a / usize(2); let q = if (z == b) { usize(1) } else { usize(2) }; z')
t('等しい後に書く','let x = a; if (x == b) { loan_write(x) { |w| store(w, usize(77)) } } else { unit }; x')
t('assert で等しい','let z = { a / usize(2) } * usize(2); if (z != a) { return b; } else { unit }; z')
t('範囲を絞った後','if (a < usize(50)) { a } else { if (b < usize(20)) { b } else { usize(20) } }')
t('割り算','a / usize(1)'); t('余り','a % usize(50)'); t('0を足す','if (a < usize(1000)) { a + usize(0) } else { b }'); t('0を引く','a - usize(0)'); t('1を掛ける','if (a < usize(1000)) { a * usize(1) } else { b }')
t('型を替えて戻す','usize(u64(a))'); t('m8を通す','let x = if (a < usize(256)) { u8(a) } else { u8(9) }; usize(u8(m8(x) + m8(u8(1))))'); t('狭めて戻す','if (a < usize(256)) { usize(u8(a)) } else { b }')
t('ビット','usize(u64(a) & u64(15))'); t('ビットそのまま','usize(u64(a) | u64(0))')
t('直和','let o = if (c) { O::S(a) } else { O::N }; match o { S(z) => { z }, N => { usize(77) }, }'); t('直和 中身を書く','let o = O::S(a); loan_write(o) { |w| match w { S(z) => { store(z, usize(77)) }, N => { unit }, } }; match o { S(z) => { z }, N => { b }, }')
t('直和 合流の後に書く','let o = if (c) { O::S(a) } else { O::S(b) }; loan_write(o) { |w| match w { S(z) => { bump(z) }, N => { unit }, } }; match o { S(z) => { z }, N => { e }, }')
t('積 欄を書く','let p = P { i: a, j: b }; loan_write(p@i) { |w| store(w, usize(77)) }; p@i'); t('積 丸ごと','let p = P { i: a, j: b }; loan_write(p) { |w| store(w, P { i: read(w@j), j: read(w@i) }) }; p@i')
t('関数を通す','id(if (c) { a } else { id(b) })'); t('同じ関数を2回','let x = id(a); let y = id(b); if (c) { y } else { x }')
t('同じ関数を2回 違う引数で','let x = g(a, c); let y = g(b, c); if (d) { y } else { usize(5) }','fn g(x: usize, c: bool) -> usize { let z = { usize(31) / usize(4) } - usize(2); if (c) { x } else { x } }\n')
t('使い回し 定数と引数','let x = h(usize(5), a); let y = h(usize(5), b); y','fn h(x: usize, y: usize) -> usize { let z = q(usize(31)) - usize(2); if (x == usize(5)) { y } else { x } }\nfn q(n: usize) -> usize { n / usize(4) }\n')
t('使い回し 関数で書く','let x = a; loan_write(x) { |w| k(w, usize(5)) }; let y = b; loan_write(y) { |w| k(w, usize(5)) }; y','fn k(w: ref<write,usize>, v: usize) -> unit { let z = q(usize(31)) - usize(2); store(w, v) }\nfn q(n: usize) -> usize { n / usize(4) }\n')
t('return と末尾','if (c) { return a; } else { unit }; if (d) { return b / usize(2); } else { unit }; b')
t('来ない腕','if (a < a) { usize(77) } else { a }')
t('&& の中','if (c && a < b) { a } else { if (!c || d) { b } else { usize(3) } }')
for k in (3,8,9,10,12,20):   # 仮引数を1つずつずらす。k 周めで初めて e に届く
    V=[f'x{i}' for i in range(k)]; ini=','.join(f' {v} = a' for v in V[:-1])+f', {V[-1]} = b'
    t(f'ずらす {k}',f'loop ({ini.strip()}, i = usize(0)) {{ if (i < usize({k+2})) {{ continue({", ".join(V[1:])}, usize(77), i + usize(1)); }} else {{ break x0; }} }}')
    t(f'ずらす b を {k}',f'loop ({ini.strip()}, i = e) {{ if (i < usize({k+2})) {{ continue({", ".join(V[1:])}, b, i + usize(1)); }} else {{ break x0; }} }}')
H='fn mk(n: usize, k: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }\n'
S=H+'struct B { data: HeapArray<u8>, n: usize }\n'
HF={}
def ht(n,b,pre=''): HF[n]=P+S+pre+'fn f(a: HeapArray<u8>, b: HeapArray<u8>, e: usize, c: bool, d: bool) -> HeapArray<u8> { '+b+' }\n'
ht('選ぶ','if (c) { release_heap(b); a } else { release_heap(a); b }'); ht('新しい物','if (c) { release_heap(b); a } else { match try_heap_array<u8>(e) { None => { release_heap(a); b }, Some(n) => { release_heap(a); release_heap(b); n }, } }')
ht('入替え','let x = B { data: a, n: e }; let old = loan_write(x) { |w| replace(w@data, b) }; release_heap(old); let B { data: dd, n: nn } = x; dd')
ht('片方だけ入替え','let x = B { data: a, n: e }; if (c) { let old = loan_write(x) { |w| replace(w@data, b) }; release_heap(old) } else { release_heap(b) }; let B { data: dd, n: nn } = x; dd')
ht('新しい物へ入替え','let x = B { data: a, n: e }; release_heap(b); match try_heap_array<u8>(e) { None => { unit }, Some(n) => { let old = loan_write(x) { |w| replace(w@data, n) }; release_heap(old) }, }; let B { data: dd, n: nn } = x; dd')
ht('関数で新しい物へ','let x = B { data: a, n: e }; release_heap(b); loan_write(x) { |w| sw(w, e) }; let B { data: dd, n: nn } = x; dd','fn sw(w: ref<write,B>, e: usize) -> unit { match try_heap_array<u8>(e) { None => { unit }, Some(n) => { let old = replace(w@data, n); release_heap(old) }, } }\n')
ht('長さの同じ写し','release_heap(b); let n = loan_read(a) { |r| len(array_span(r)) }; match try_heap_array<u8>(n) { None => { a }, Some(z) => { release_heap(a); z }, }')
def one(g):
    n,t,heap=g
    with tempfile.TemporaryDirectory() as D:
        if heap: t+='export(c) fn go(x: usize, y: usize, e: usize, c: bool, d: bool) -> usize { match try_heap_array<u8>(x) { None => { usize(99999) }, Some(a) => { match try_heap_array<u8>(y) { None => { release_heap(a); usize(99999) }, Some(b) => { let r = f(a, b, e, c, d); let n = loan_read(r) { |h| len(array_span(h)) }; release_heap(r); n }, } }, } }\n'
        else: t+='export(c) fn go(a: usize, b: usize, e: usize, c: bool, d: bool) -> usize { f(a, b, e, c, d) }\n'
        t+='fn main() -> unit { unit }\n'; open(D+'/x.nl','w').write(t)
        a=subprocess.run([K,'--audit-summaries',D+'/x.nl'],capture_output=True,text=True)
        if a.returncode: return n,'断る '+a.stderr.split('\n')[0][-130:]
        J=[json.loads(l) for l in a.stdout.split('\n') if l.startswith('{"function":"f"')]
        R=[r for r in J[0]['relations'] if r.get('one_of') or r.get('length_one_of') or r.get('entry_value_of')]
        if not R: return n,'印なし'
        m=sorted({o['parameter'] for o in (R[0].get('one_of') or R[0].get('length_one_of') or [])}) or [R[0]['entry_value_of']]
        l=subprocess.run([K,'--emit-c-library',D+'/y',D+'/x.nl'],capture_output=True,text=True)
        if l.returncode: return n,'印 '+str(m)+' Cなし'
        open(D+'/d.c','w').write('#include "y.h"\n#include <stdio.h>\nint main(void){size_t v[]={0,1,2,3,5,7,10,14,19,20,49,50,77,200,255,300};for(int i=0;i<16;i++)for(int j=0;j<16;j++)for(int k=0;k<16;k++)for(int q=0;q<4;q++){size_t a=v[i],b=v[j],e=v[k],r=go(a,b,e,q&1,q>>1);if(r!=99999&&!('+'||'.join('r=='+x for x in m)+')){printf("a=%zu b=%zu e=%zu q=%d r=%zu",a,b,e,q,r);return 9;}}return 0;}')
        z=subprocess.run(['gcc-14','-O1','-w',D+'/y.c',D+'/d.c','-o',D+'/d'],capture_output=True,text=True)
        if z.returncode: return n,'組めない '+z.stderr[:200]
        r=subprocess.run([D+'/d'],capture_output=True,text=True,timeout=60)
        return n,('印は正しい ' if not r.returncode else '!!! 嘘の印 ')+str(m)+' '+r.stdout
if __name__=='__main__':
    K=sys.argv[1]
    with ThreadPoolExecutor(4) as p:
        for n,w in p.map(one,[(n,t,0) for n,t in F.items()]+[('長さ '+n,t,1) for n,t in HF.items()]): print(w[:220],'|',n)
