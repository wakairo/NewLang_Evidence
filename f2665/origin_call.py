"""呼ぶ側：one_of の印から作った事実で、範囲外が通らないか。python3 origin_call.py newlangc…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import run
I='fn nop(x: u8) -> u8 { x }\n'; IX='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; loan_read(t) { |q| read(element(array_span(q), usize(%s))) }'
L=[]
def c(n,ok,pre,body): L.append((n,ok,I+pre+'export(c) fn go(c: bool, d: bool) -> u8 { '+body+' }\nfn main() -> unit { unit }\n'))
def perm(f): return f
P2='fn f(a: u8, b: u8, p: bool) -> u8 { if (p) { a } else { nop(b) } }\n'
c('2つ','良',P2,'let v = f(u8(1), u8(3), c); '+IX%'v'); c('2つ 左が範囲外','悪',P2,'let v = f(u8(200), u8(3), c); '+IX%'v'); c('2つ 右が範囲外','悪',P2,'let v = f(u8(1), u8(200), c); '+IX%'v')
P3='fn f(a: u8, b: u8, e: u8, p: bool, q: bool) -> u8 { if (p) { a } else { if (q) { b } else { nop(e) } } }\n'
for i in range(3):
    a=['5','7','9']; a[i]='0'; c(f'0で割る {i}','悪',P3,'let v = f('+', '.join(f'u8({x})' for x in a)+', c, d); u8(100) / v')
    a=['1','2','3']; a[i]='9'; c(f'3つ 範囲外 {i}','悪',P3,'let v = f('+', '.join(f'u8({x})' for x in a)+', c, d); '+IX%'v')
c('0で割らない','良',P3,'let v = f(u8(5), u8(7), u8(9), c, d); u8(100) / v')
for bad in (0,1):   # 差 -1 と最小の割り算（excludes_ones）
    c(f'符号 {bad}','悪' if bad else '良','fn f(a: i8, b: i8, p: bool) -> i8 { let n = nop(u8(1)); if (p) { a } else { b } }\n',f'let v = f(i8(1), i8({"-1" if bad else "2"}), c); let w = {{ i8(-128) / v }}; u8(0)')
for n in (30,31,32,33,40):   # 32個の数え方の境目。最後の1つだけ範囲外
    S=f'struct W {{ '+', '.join(f'f{i}: u8' for i in range(8))+' }\n'; k=n//8; r=n%8
    ps=[f'w{i}: W' for i in range(k)]+[f'x{i}: u8' for i in range(r)]+['y: u8','z: u8']
    for bad in ('y','z',None):
        val=lambda q: '200' if q==bad else '2'
        ar=['W { '+', '.join(f'f{i}: u8(1)' for i in range(8))+' }']*k+['u8(1)']*r+[f'u8({val("y")})',f'u8({val("z")})']
        c(f'数 {n} 範囲外 {bad}','悪' if bad else '良',S+f'fn f({", ".join(ps)}, p: bool) -> u8 {{ if (p) {{ y }} else {{ nop(z) }} }}\n',f'let v = f({", ".join(ar)}, c); '+IX%'v')
MX='struct M { a: u8, b: usize, e: bool, g: u8 }\n'
for bad in ('a','b','g',None):
    v=lambda q: '200' if q==bad else '2'
    c(f'型の混じる積 {bad}','悪' if bad in('g','a') else '良',MX+'fn f(m: M, p: bool) -> u8 { if (p) { m@a } else { nop(m@g) } }\n',f'let v = f(M {{ a: u8({v("a")}), b: usize({v("b")}), e: d, g: u8({v("g")}) }}, c); '+IX%'v')
AR='fn f(m: Array<u8,3>, y: u8, p: bool) -> u8 { let k = loan_read(m) { |r| read(element(array_span(r), usize(1))) }; if (p) { k } else { nop(y) } }\n'
for bad in (0,1,2,3,None):
    v=lambda q: '200' if q==bad else '2'
    c(f'配列の引数 {bad}','悪' if bad in(1,3) else '良',AR,f'let v = f(Array<u8,3> {{ u8({v(0)}), u8({v(1)}), u8({v(2)}) }}, u8({v(3)}), c); '+IX%'v')
PR='struct R { x: u8, y: u8 }\n'
for bad in (0,1):
    c(f'結果の欄 {bad}','悪' if bad else '良',PR+'fn f(a: u8, b: u8, p: bool) -> R { let n = nop(a); if (p) { R { x: a, y: b } } else { R { x: a, y: a } } }\n','let v = f(u8(1), u8(200), c); '+IX%('v@y' if bad else 'v@x'))
c('呼ぶ側で書き換えた後','悪',P2,'let x = u8(1); let y = u8(2); loan_write(x) { |w| store(w, u8(200)) }; let v = f(x, y, c); '+IX%'v')
c('結果を書き換えた後','悪',P2,'let v = f(u8(1), u8(2), c); loan_write(v) { |w| store(w, u8(200)) }; '+IX%'v')
c('2段 範囲外','悪',P2+'fn g(a: u8, b: u8, e: u8, p: bool) -> u8 { let v = f(a, b, p); f(v, e, p) }\n','let v = g(u8(1), u8(2), u8(200), c); '+IX%'v')
c('2段','良',P2+'fn g(a: u8, b: u8, e: u8, p: bool) -> u8 { let v = f(a, b, p); f(v, e, p) }\n','let v = g(u8(1), u8(2), u8(3), c); '+IX%'v')
c('くり返しでずらす 範囲外','悪','fn f(a: u8, b: u8, p: bool) -> u8 { let n = nop(a); loop (x = a, y = a, z = b, i = usize(0)) { if (i < usize(5)) { continue(y, z, b, i + usize(1)); } else { break x; } } }\n','let v = f(u8(1), u8(200), c); '+IX%'v')
c('くり返しでずらす 定数','悪','fn f(a: u8, b: u8, p: bool) -> u8 { let n = nop(a); loop (x = a, y = a, z = a, i = usize(0)) { if (i < usize(5)) { continue(y, z, u8(200), i + usize(1)); } else { break x; } } }\n','let v = f(u8(1), u8(1), c); '+IX%'v')
c('来ない腕の事実','悪',P2,'let x = if (c) { u8(1) } else { u8(200) }; let v = if (c) { f(x, x, d) } else { f(x, u8(1), d) }; '+IX%'v')
c('確かめた後の引数','良',P2,'let x = if (c) { u8(1) } else { u8(200) }; if (x < u8(4)) { let v = f(x, x, d); '+IX%'v'+' } else { u8(0) }')
H='fn pk(a: HeapArray<u8>, b: HeapArray<u8>, p: bool) -> HeapArray<u8> { if (p) { release_heap(b); a } else { release_heap(a); b } }\n'
def hp(x,y,i,pre=H): return f'match try_heap_array<u8>(usize({x})) {{ None => {{ u8(0) }}, Some(a) => {{ match try_heap_array<u8>(usize({y})) {{ None => {{ release_heap(a); u8(0) }}, Some(b) => {{ let k = pk(a, b, c); let o = loan_read(k) {{ |h| read(element(array_span(h), usize({i}))) }}; release_heap(k); o }}, }} }}, }}'
c('長さ 短い方','良',H,hp(8,4,3)); c('長さ 長い方','悪',H,hp(8,4,4)); c('長さ 逆','悪',H,hp(4,8,4)); c('長さ 0','悪',H,hp(4,0,0))
if __name__=='__main__':
    for k in sys.argv[1:]:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        C=collections.Counter(); print('##',k)
        for (n,ok,t),(q,l,g,r) in zip(L,R):
            C[ok+('受理' if q==0 else '断る')]+=1
            if ok=='悪' and (q==0 or l==0) or r and r!='動いた' or (q==0)!=(l==0) or ok=='良' and q or g.startswith('P'): print('!!! 誤受理' if ok=='悪' and q==0 else '見る',ok,n,q,l,g,r[:200])
        print(dict(C))
