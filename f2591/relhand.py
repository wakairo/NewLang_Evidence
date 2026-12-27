# PR 2593（くり返しの中の数の関係）の差分を読んで、危ないと思った所の手書きの例。python3 relhand.py newlangc…
import subprocess,sys,tempfile
SP='s: span<write,u8>, n: usize, w: usize'
def go(b,pre=''): return pre+f'export(c) fn go(nonnull s: span<write,u8>, n: usize, w: usize, q: bool) -> usize {{ {b} }}\n'
R=lambda e:f'usize(read(element(s, {e})))'
HA=lambda some,none,after='',cnt='n':f'let c = match try_heap_array<u8>({cnt}) {{ None => {{ {none} }}, Some(h) => {{ {some} }}, }}; {after}'
P='struct P { a: usize, b: usize }\n'
FIND='fn f(s: span<write,u8>, n: usize) -> usize { let r = loop (i = usize(0)) { if (i < len(s)) { if (usize(read(element(s, i))) == n) { return i; } else { unit }; continue(i + usize(1)); } else { break i; } }; r }\n'
C=[
# 範囲の大きさの事実。長さが測られた所だけで使えるか
('悪','確保に失敗した側で n+1',go(HA('release_heap(h); usize(0)','n + usize(1)','c'))),
('悪','確保の後で n+1（失敗もある）',go(HA('release_heap(h); usize(0)','usize(0)','c / usize(2) + { n + usize(1) }'))),
('悪','長さを測ったが失敗もある',go(HA('let k = loan_read(h) { |x| len(array_span(x)) }; release_heap(h); k / usize(2)','usize(0)','n + usize(1)'))),
('悪','別の数の確保',go(HA('let k = loan_read(h) { |x| len(array_span(x)) }; release_heap(h); w + k','usize(0)','c'))),
('悪','len+len+2',go('{ len(s) + len(s) } + usize(2)')),
('良','len+len+1',go('{ len(s) + len(s) } + usize(1)')),
('悪','小さく切った範囲から n を縛る',go('let k = if (q) { len(s) } else { usize(0) }; n + k')),
('良','if の片側だけで測り、その側だけ1を足す',go('let k = if (q && n < len(s)) { usize(1) } else { usize(0) }; n + k')),
('悪','&& の左が偽なら右は測られない',go('if (q && n <= len(s)) { usize(1) } else { n + usize(1) }')),
('良','&& の左を先に測る',go('if (n <= len(s) && q) { n + usize(1) } else { usize(1) }')),
('悪','|| の後',go('if (q || n <= len(s)) { n + usize(1) } else { usize(0) }')),
# 右側だけで計算した積
('悪','右側の積は、左が偽なら計算されない',go('if (q && w * n < len(s)) { usize(1) } else { if (n < usize(3)) { w * n } else { usize(0) } }')),
('悪','確かめた積の後、大きい因子',go('if (usize(0) < n && w <= len(s) / n) { let a = w * n; { w + usize(1) } * n } else { usize(0) }')),
('良','商より小さい因子なら、1つ足してもよい',go('if (usize(0) < n && w < len(s) / n) { { w + usize(1) } * n } else { usize(0) }')),
('悪','商と等しい時の、1行先',go('if (usize(0) < n && w <= len(s) / n) { let a = w * n; if (usize(0) < n) { '+R('a')+' } else { usize(0) } } else { usize(0) }')),
('良','商より小さい時の、行の先頭',go('if (usize(0) < n && w < len(s) / n) { let a = w * n; '+R('a')+' } else { usize(0) }')),
('悪','右側の積、else で同じ積',go('if (q && w * n < len(s)) { usize(1) } else { w * n }')),
('悪','右側の積、確かめの無い後',go('if (n < usize(9)) { if (w < usize(9)) { let a = if (q && w * n < len(s)) { usize(1) } else { usize(2) }; a } else { let a = if (q && w * n < len(s)) { usize(1) } else { usize(2) }; w * n } } else { usize(0) }').replace('w < usize(9)','w < usize(9) && q')),
('悪','右側の積、小さい因子で',go('if (q || n == usize(0)) { usize(1) } else { if (usize(0) < n && w <= len(s) / n && w * n < len(s)) { usize(1) } else { if (usize(0) < n) { { w / usize(2) } * n } else { usize(0) } } }')),
('良','右側の積、その側で小さい因子',go('if (usize(0) < n && w <= len(s) / n && w * n < len(s)) { { w / usize(2) } * n } else { usize(0) }')),
# 関数の出口
('良','見つけた位置',go('let k = f(s, n); if (k < len(s)) { '+R('k')+' } else { len(s) - k }',FIND)),
('悪','見つけた位置を、確かめない',go('let k = f(s, n); '+R('k'),FIND)),
('悪','片方の出口が大きい',go('let k = f(s, n); len(s) - k','fn f(s: span<write,u8>, n: usize) -> usize { if (n < usize(3)) { return n; } else { unit }; len(s) }\n')),
('悪','くり返しの中の出口が1つ大きい',go('let k = f(s, n); len(s) - k',FIND.replace('return i;','return i + usize(1);').replace('i < len(s)','i <= len(s) && i < len(s)').replace('break i;','break i + usize(1);'))),
('良','くり返しの中の出口が1つ大きいが、範囲の中',go('let k = f(s, n); len(s) - k',FIND.replace('return i;','return i + usize(1);'))),
('悪','別の範囲で探した位置',go('let g = Array<u8,3>{u8(0), u8(0), u8(0)}; let k = f(s, n); loan_write(g) { |z| len(array_span(z)) - k }',FIND)),
('悪','2つの範囲を取り違える',go('let k = f(s, n); '+R('k'),'fn f(s: span<write,u8>, n: usize) -> usize { n % { usize(1) + len(s) } }\n')),
('悪','呼ぶ側の条件は1回目だけ',go('if (n <= len(s)) { let a = f(s, n); let b = f(s, w); let c = a - n; b - w } else { usize(0) }','fn f(s: span<write,u8>, n: usize) -> usize { let r = loop (i = n) { if (i < len(s)) { continue(i + usize(1)); } else { break len(s); } }; r }\n')),
('良','呼ぶ側の条件を使う',go('if (n <= len(s)) { let a = f(s, n); a - n } else { usize(0) }','fn f(s: span<write,u8>, n: usize) -> usize { let r = loop (i = n) { if (i < len(s)) { continue(i + usize(1)); } else { break len(s); } }; r }\n')),
('悪','同じ呼出しを2つの条件の下で',go('let a = if (n <= len(s)) { let a1 = f(s, n); a1 - n } else { usize(0) }; let b = f(s, n); b - n','fn f(s: span<write,u8>, n: usize) -> usize { let r = loop (i = n) { if (i < len(s)) { continue(i + usize(1)); } else { break len(s); } }; r }\n')),
('悪','くり返しの中で、前の周の結果',go('let r = loop (i = usize(0), p = usize(0)) { if (i < usize(4)) { let k = f(s, i + p); let d = k - p; continue(i + usize(1), k); } else { break p; } }; r',FIND)),
# 束で返す
('良','束で返した位置と長さ',go('let P { a, b } = f(s, n); if (a < b) { '+R('a')+' } else { usize(0) }',P+'fn f(s: span<write,u8>, n: usize) -> P { if (n < len(s)) { P { a: n, b: len(s) } } else { P { a: usize(0), b: usize(0) } } }\n')),
('悪','束の欄の取違え',go('let P { a, b } = f(s, n); if (b < a) { '+R('b')+' } else { b - a }',P+'fn f(s: span<write,u8>, n: usize) -> P { if (n < len(s)) { P { a: n, b: len(s) } } else { P { a: usize(1), b: usize(0) } } }\n')),
('悪','束の片方の出口だけ関係が違う',go('let P { a, b } = f(s, n); b - a',P+'fn f(s: span<write,u8>, n: usize) -> P { if (n < len(s)) { return P { a: n, b: len(s) }; } else { unit }; P { a: n, b: len(s) } }\n')),
('良','束の関係',go('let P { a, b } = f(s, n); b - a',P+'fn f(s: span<write,u8>, n: usize) -> P { if (n < len(s)) { return P { a: n, b: len(s) }; } else { unit }; P { a: len(s), b: len(s) } }\n')),
('悪','2つの束を混ぜる',go('let x = f(s, n); let y = f(s, w); let P { a, b } = x; let P { a: c, b: d } = y; d - a',P+'fn f(s: span<write,u8>, n: usize) -> P { if (n < usize(9)) { P { a: n, b: n + usize(1) } } else { P { a: usize(0), b: usize(0) } } }\n')),
# 符号付きの割り算
('悪','最小値/-1、別々の周で確かめる',go('usize(0)','fn d(a: i32, b: i32) -> i32 { if (b == i32(0)) { return i32(0); } else { unit }; if (q0(a) || q0(b)) { return i32(0); } else { unit }; a / b }\nfn q0(a: i32) -> bool { a == i32(5) }\n')),
('良','最小値か-1の片方を断る',go('usize(0)','fn d(a: i32, b: i32) -> i32 { if (b == i32(0)) { return i32(0); } else { unit }; if (b == i32(0) - i32(1)) { return i32(0); } else { unit }; a / b }\n')),
('悪','a と b が逆',go('usize(0)','fn d(a: i32, b: i32) -> i32 { if (b == i32(0)) { return i32(0); } else { unit }; if (a == i32(0) - i32(1)) { return i32(0); } else { unit }; a / b }\n')),
('悪','&& と || の取違え',go('usize(0)','fn d(a: i32, b: i32, m: i32) -> i32 { if (b == i32(0)) { return i32(0); } else { unit }; if (a == m && b == i32(0) - i32(1)) { return i32(0); } else { unit }; a / b }\n')),
# くり返しの外の関係を、内側が使う
('悪','外の関係が、2周目に破れる',go('let r = loop (i = usize(0), c = usize(0)) { if (i < len(s)) { let z = loop (j = usize(0), k = c) { if (j < usize(2)) { let v = '+R('c')+'; continue(j + usize(1), k + usize(1)); } else { break k; } }; continue(i + usize(1), z); } else { break c; } }; r')),
('良','外の関係を、内側で使う',go('let r = loop (i = usize(0), c = usize(0)) { if (i < len(s)) { let z = loop (j = usize(0), k = c) { if (j < usize(1)) { let v = '+R('c')+'; continue(j + usize(1), c + usize(1)); } else { break i + usize(1); } }; continue(i + usize(1), z); } else { break c; } }; r')),
('悪','差が保たれない2つの変数',go('let r = loop (i = len(s), c = usize(0)) { if (usize(0) < i) { let e = if (q) { c + usize(2) } else { c }; continue(i - usize(1), e); } else { break c; } }; len(s) - r')),
('良','差が保たれる2つの変数',go('let r = loop (i = len(s), c = usize(0)) { if (usize(0) < i) { let e = if (q) { c + usize(1) } else { c }; continue(i - usize(1), e); } else { break c; } }; len(s) - r')),
('悪','余りの下限',go('if (usize(1) < n) { let k = len(s) / n; let j = k * n; let m = j + n; '+'m - len(s) - usize(1)'.replace(' - usize(1)','')+' } else { usize(0) }').replace('m - len(s)','len(s) - m')),
('良','2以上で割った数の2倍',go('if (usize(1) < n) { let k = w / n; k + k } else { usize(0) }')),
('悪','1以上で割った数の2倍',go('if (usize(0) < n) { let k = w / n; k + k } else { usize(0) }')),
]
if __name__=='__main__':
    for k in sys.argv[1:]:
        bad=0; g=0
        with tempfile.TemporaryDirectory() as d:
            for want,nm,t in C:
                open(d+'/a.nl','w').write(t); q=subprocess.run([k,'--check',d+'/a.nl'],capture_output=True,text=True,timeout=120); e=q.stderr[q.stderr.find('error'):][:150].split('\n')[0] if q.returncode else '受理'
                f=want=='悪' and not q.returncode; bad+=f; print('!!! 誤受理' if f else '   ',want,nm,'→',e)
        print(k,len(C),'本 誤受理',bad)
