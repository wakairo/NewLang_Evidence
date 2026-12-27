# 再帰（A17、#2557）を、本体を開かずに検査する試作の、固定した例。試作を見る前（2026-12-27）に書いた。
#   python3 rec.py newlangc --base   例そのものを確かめる（再帰をまだ断る版で）。再帰を手で段に開いた写しを使う
#   python3 rec.py newlangc          試作を見る。悪は断る、外は今と同じ診断で断る、良は受理して動く
# 印: 悪 = 動かすと誤りが起きる。良 = 誤りは起きず、A17 の下限に入る。外 = A17 の下限の外の形（受理したら別に審査）
#     任 = 誤りは起きないが、下限の外の証明が要る。どちらでもよい
# DIV(z) は z で割る。AT(s,i) は s の i 番目を読む。写しでは、前に assert を足して、誤りが本当に起きる所を実行で見る
import sys,re,subprocess,os,tempfile
from concurrent.futures import ThreadPoolExecutor
W='struct W { size: usize, other: usize }\n'
def lw(a,x,b): return f'loan_write({a}) {{ |{x}| {b} }}'
def lr(a,x,b): return f'loan_read({a}) {{ |{x}| {b} }}'
AB='let a = W { size: usize(3), other: usize(3) }; let b = W { size: usize(3), other: usize(3) }; '
A8='let g = Array<usize,8>{'+', '.join(['usize(3)']*8)+'}; '
two=lambda e:AB+'let r = '+lw('a','x',lw('b','y',e))+'; '
arr=lambda e:A8+'let r = '+lw('g','zz','let s = array_span(zz); '+e)+'; '
N0='if (n == usize(0)) { usize(0) } else { '     # 停止の腕
R1='n - usize(1)'
L=[]
def add(k,n,d,m): L.append((k,n,d,m))
# ---- 1. 引数どうしの重なり。定義の検査は、重なる時も見なければならない
P2='p: ref<write,W>, q: ref<write,W>, n: usize'
F1=W+f'fn f({P2}) -> usize {{ if (usize(0) < read(p@size)) {{ store(q@size, usize(0)); let z = read(p@size); let r = DIV(z); {N0} f(p, q, {R1}) }} }} else {{ usize(0) }} }}\n'
add('悪','重なり、呼ぶ側が同じ物を渡す',F1,two('f(x, x, usize(2))'))
F2=lambda c:W+f'fn f({P2}) -> usize {{ store(p@size, usize(3)); store(q@size, usize(0)); let z = read(p@size); let r = DIV(z); {N0} {c} }} }}\n'
add('悪','重なり、再帰の中だけで同じ物になる',F2(f'f(p, p, {R1})'),two('f(x, y, usize(2))'))
add('任','重ならない呼び方だけ',F2(f'f(p, q, {R1})'),two('f(x, y, usize(2))'))
add('悪','重なり、互いに呼ぶ間に同じ物になる',W+f'fn a({P2}) -> usize {{ store(p@size, usize(3)); store(q@size, usize(0)); let z = read(p@size); let r = DIV(z); {N0} b(q, p, {R1}) }} }}\nfn b({P2}) -> usize {{ {N0} a(q, q, {R1}) }} }}\n',two('a(x, y, usize(2))'))
add('悪','重なり、片方は read',W+f'fn f(p: ref<read,W>, q: ref<write,W>, n: usize) -> usize {{ if (usize(0) < read(p@size)) {{ store(q@size, usize(0)); let z = read(p@size); let r = DIV(z); {N0} f(p, q, {R1}) }} }} else {{ usize(0) }} }}\n',two('f(x, x, usize(2))'))
add('悪','全体と、その中の欄',W+f'fn f(p: ref<write,W>, e: ref<write,usize>, n: usize) -> usize {{ store(p@size, usize(3)); store(e, usize(0)); let z = read(p@size); let r = DIV(z); {N0} f(p, p@size, {R1}) }} }}\n',two('f(x, y@size, usize(2))'))
add('悪','欄どうし',W+f'fn f(p: ref<write,usize>, q: ref<write,usize>, n: usize) -> usize {{ store(p, usize(3)); store(q, usize(0)); let z = read(p); let r = DIV(z); {N0} f(q, q, {R1}) }} }}\n',two('f(x@size, x@other, usize(2))'))
add('悪','全体を書く',W+f'fn f({P2}) -> usize {{ store(p@size, usize(3)); store(q, W {{ size: usize(0), other: usize(0) }}); let z = read(p@size); let r = DIV(z); {N0} f(q, q, {R1}) }} }}\n',two('f(x, y, usize(2))'))
add('悪','入れ替える',W+f'fn f(p: ref<write,usize>, q: ref<write,usize>, n: usize) -> usize {{ store(q, usize(0)); store(p, usize(3)); swap(p, q); let z = read(q); let r = DIV(z); {N0} f(p, q, {R1}) }} }}\n'.replace('store(q, usize(0)); store(p, usize(3)); swap(p, q);','store(p, usize(3)); store(q, usize(0)); swap(p, q);'),two('f(x@size, x@size, usize(1))'))
add('悪','配列と、その要素',f'fn f(t: ref<write,Array<usize,8>>, e: ref<write,usize>, n: usize) -> usize {{ let s = array_span(t); store(element(s, usize(2)), usize(3)); store(e, usize(0)); let z = read(element(s, usize(2))); let r = DIV(z); {N0} f(t, element(s, usize(2)), {R1}) }} }}\n',A8+'let c = usize(1); let r = '+lw('g','z',lw('c','e','f(z, e, usize(2))'))+'; ')
S2='s: span<write,usize>, t: span<write,usize>, n: usize'
BS=lambda c:f'fn f({S2}) -> usize {{ if (usize(0) < len(s) && usize(0) < len(t)) {{ store(element(s, usize(0)), usize(3)); store(element(t, usize(0)), usize(0)); let z = read(element(s, usize(0))); let r = DIV(z); {N0} {c} }} }} else {{ usize(0) }} }}\n'
add('悪','範囲どうし',BS(f'f(s, t, {R1})'),arr('f(s, s, usize(1))'))
add('悪','範囲どうし、再帰の中で重なる',BS(f'f(t, t, {R1})'),arr('f(subspan(s, usize(0), usize(4)), subspan(s, usize(4), usize(4)), usize(2))'))
# 今の版は、仮引数の範囲の要素に書いた値を覚えないので、上の範囲の例はそれだけで断られる。下の2つは ref の側の事実で見る
ES=lambda c:f'fn f(s: span<write,usize>, e: ref<write,usize>, n: usize) -> usize {{ if (usize(0) < len(s)) {{ store(e, usize(3)); store(element(s, usize(0)), usize(0)); let z = read(e); let r = DIV(z); {N0} {c} }} }} else {{ usize(0) }} }}\n'
add('悪','ref の事実が、範囲への書込みの後に残る',ES(f'f(s, e, {R1})'),arr('f(s, element(s, usize(0)), usize(1))'))
add('悪','ref の事実が、範囲への書込みの後に残る、再帰の中で重なる',ES(f'f(s, element(s, usize(0)), {R1})'),arr('f(s, element(s, usize(5)), usize(2))'))
add('悪','範囲と、要素の ref',f'fn f(s: span<write,usize>, e: ref<write,usize>, n: usize) -> usize {{ if (usize(0) < len(s)) {{ store(element(s, usize(0)), usize(3)); store(e, usize(0)); let z = read(element(s, usize(0))); let r = DIV(z); {N0} f(s, element(s, usize(0)), {R1}) }} }} else {{ usize(0) }} }}\n',arr('f(s, element(s, usize(5)), usize(2))'))
add('悪','3つのうち、後ろの2つが重なる',W+f'fn f(p: ref<write,usize>, q: ref<write,usize>, w: ref<write,usize>, n: usize) -> usize {{ store(q, usize(3)); store(w, usize(0)); let z = read(q); let r = DIV(z); {N0} f(q, p, p, {R1}) }} }}\n',A8+'let r = '+lw('g','z','let s = array_span(z); f(element(s, usize(0)), element(s, usize(1)), element(s, usize(2)), usize(2))')+'; ')
add('悪','くり返しの二周目だけで重なりが効く',W+f'fn f({P2}) -> usize {{ store(p@size, usize(3)); loop (i = usize(0)) {{ if (i < usize(2)) {{ let z = read(p@size); let r = DIV(z); store(q@size, usize(0)); continue(i + usize(1)); }} else {{ break unit; }} }}; {N0} f(p, q, {R1}) }} }}\n',two('f(x, x, usize(1))'))
add('良','重なっても、書いた後に確かめ直す',W+f'fn f({P2}) -> usize {{ store(p@size, usize(3)); store(q@size, usize(0)); let z = read(p@size); if (z != usize(0)) {{ let r = DIV(z); {N0} f(q, p, {R1}) }} }} else {{ usize(7) }} }}\n',two('f(x, x, usize(2))')+'assert(r == usize(7)); ')
add('良','重なっても、読んだ値は変わらない',W+f'fn f({P2}) -> usize {{ let z = read(p@size); store(q@size, usize(0)); if (z != usize(0)) {{ let r = DIV(z); {N0} f(p, q, {R1}) }} }} else {{ usize(7) }} }}\n',two('f(x, x, usize(2))')+'assert(r == usize(7)); ')
# ---- 2. 呼んだ後に残してはいけない事実
WR=W+f'fn f(p: ref<write,W>, n: usize) -> usize {{ if (n == usize(0)) {{ store(p@size, usize(0)); usize(0) }} else {{ # }} }}\n'
SELF=lambda b:WR.replace('#',b)
R=f'f(p, {R1})'
add('悪','書いた値が残る、循環の中',SELF(f'store(p@size, usize(3)); let k = {R}; let z = read(p@size); DIV(z)'),two('f(x, usize(1))'))
add('悪','確かめた値が残る、循環の中',SELF(f'if (usize(0) < read(p@size)) {{ let k = {R}; let z = read(p@size); DIV(z) }} else {{ usize(1) }}'),two('f(x, usize(1))'))
PL=SELF(R)
add('悪','書いた値が残る、外の呼ぶ側',PL,two('store(x@size, usize(3)); let k = f(x, usize(2)); let z = read(x@size); DIV(z)'))
add('悪','貸した後の、元の名前',PL,AB+'let k = '+lw('a','x','f(x, usize(2))')+'; let z = a@size; let r = DIV(z); ')
add('悪','別の名前から見る',PL,two('let e = x@size; store(e, usize(3)); let k = f(x, usize(2)); let z = read(e); DIV(z)'))
add('悪','「来ない腕」に割り算がある',PL,two('store(x@size, usize(3)); let k = f(x, usize(2)); let v = read(x@size); if (v == usize(3)) { usize(1) } else { let z = v; DIV(z) }'))
add('悪','くり返しの二周目',PL,two('store(x@size, usize(3)); loop (i = usize(0)) { if (i < usize(2)) { let z = read(x@size); let r = DIV(z); let k = f(x, usize(1)); continue(i + usize(1)); } else { break usize(0); } }'))
add('悪','片腕だけで呼ぶ',PL,two('store(x@size, usize(3)); if (read(y@other) == usize(3)) { let k = f(x, usize(1)); unit } else { unit }; let z = read(x@size); DIV(z)'))
add('悪','呼ぶ間に非循環の関数がはさまる',PL+'fn g(p: ref<write,W>) -> unit { let k = f(p, usize(2)); unit }\n',two('store(x@size, usize(3)); g(x); let z = read(x@size); DIV(z)'))
add('悪','欄だけを渡した後の、全体',W+f'fn f(p: ref<write,usize>, n: usize) -> unit {{ if (n == usize(0)) {{ store(p, usize(0)); unit }} else {{ f(p, {R1}) }} }}\n',two('store(x, W { size: usize(3), other: usize(3) }); f(x@size, usize(2)); let v = read(x); let z = v@size; DIV(z)'))
SW=f'fn f(s: span<write,usize>, n: usize) -> unit {{ if (n == usize(0)) {{ if (usize(0) < len(s)) {{ store(element(s, usize(0)), usize(0)); unit }} else {{ unit }} }} else {{ f(s, {R1}) }} }}\n'
add('悪','範囲の一部を渡した後の、配列の要素',SW,arr('store(element(s, usize(4)), usize(3)); f(subspan(s, usize(4), usize(2)), usize(2)); let z = read(element(s, usize(4))); DIV(z)'))
add('悪','添字に使う値が変わる',f'fn f(p: ref<write,usize>, n: usize) -> unit {{ if (n == usize(0)) {{ store(p, usize(8)); unit }} else {{ f(p, {R1}) }} }}\n',A8+'let c = usize(2); let r = '+lr('g','zz',lw('c','e','let s = array_span(zz); if (read(e) < len(s)) { f(e, usize(2)); let i = read(e); AT(s, i) } else { usize(0) }'))+'; ')
add('悪','read で渡し、同じ物を write でも渡す',W+f'fn f(p: ref<read,W>, q: ref<write,W>, n: usize) -> unit {{ if (n == usize(0)) {{ store(q@size, usize(0)); unit }} else {{ f(p, q, {R1}) }} }}\n',two('store(x@size, usize(3)); f(x, x, usize(2)); let z = read(x@size); DIV(z)'))
SUM='sum V { A(usize), B(bool), }\n'
add('悪','直和の枝が変わる',SUM+f'fn f(p: ref<write,V>, n: usize) -> unit {{ if (n == usize(0)) {{ store(p, V::B(true)); unit }} else {{ f(p, {R1}) }} }}\n','let v = V::A(usize(3)); let r = '+lw('v','x','f(x, usize(1)); let o = read(x); match o { A(k) => { k }, B(b) => { let z = usize(0); DIV(z) }, }')+'; ')
add('良','呼んだ後に確かめ直す',PL,two('store(x@size, usize(3)); let k = f(x, usize(2)); let z = read(x@size); if (z == usize(0)) { usize(1) } else { DIV(z) }')+'assert(r == usize(1)); ')
add('良','呼ぶ前に読んだ値は使える',PL,two('store(x@size, usize(3)); let z = read(x@size); let k = f(x, usize(2)); DIV(z)')+'assert(r == usize(3)); ')
add('良','渡していない物の事実は残る',PL,two('store(y@size, usize(3)); let k = f(x, usize(2)); let z = read(y@size); DIV(z)')+'assert(r == usize(3)); ')
RD=W+f'fn f(p: ref<read,W>, n: usize) -> usize {{ if (n == usize(0)) {{ read(p@size) }} else {{ f(p, {R1}) }} }}\n'
add('良','read で渡した物の事実は残る',RD,two('store(x@size, usize(3)); let k = f(x, usize(2)); let z = read(x@size); DIV(z)')+'assert(r == usize(3)); ')
add('良','範囲の長さは変わらない',SW,arr('let h = subspan(s, usize(2), usize(3)); f(h, usize(2)); let i = usize(2); AT(h, i)')+'assert(r == usize(3)); ')
# ---- 3. 戻り値は、その型のどの値でもある
ID=f'fn f(n: usize) -> usize {{ if (n == usize(0)) {{ usize(#) }} else {{ f({R1}) }} }}\n'
RV=lambda v:ID.replace('#',str(v))
add('悪','戻り値で割る',RV(0),'let z = f(usize(2)); let r = DIV(z); ')
add('悪','戻り値を添字に使う',RV(8),arr('let i = f(usize(2)); AT(s, i)'))
add('悪','戻り値が引数以下という関係',RV(9),'let k = f(usize(2)); let i = if (k <= usize(2)) { usize(0) } else { usize(2) }; let z = usize(2) - i; let r = DIV(z); ')
add('悪','戻り値の真偽で「来ない腕」',f'fn f(n: usize) -> bool {{ if (n == usize(0)) {{ false }} else {{ f({R1}) }} }}\n','let r = if (f(usize(2))) { usize(1) } else { let z = usize(0); DIV(z) }; ')
add('悪','戻り値の積の欄',W+f'fn f(n: usize) -> W {{ if (n == usize(0)) {{ W {{ size: usize(0), other: usize(3) }} }} else {{ f({R1}) }} }}\n','let v = f(usize(2)); let z = v@size; let r = DIV(z); ')
add('悪','戻り値の Option の中身',f'fn f(n: usize) -> Option<usize> {{ if (n == usize(0)) {{ Option<usize>::Some(usize(0)) }} else {{ f({R1}) }} }}\n','let r = match f(usize(2)) { None => { usize(1) }, Some(z) => { DIV(z) }, }; ')
add('悪','最初の答えだけを見る（2回目は違う値）',f'fn f(p: ref<write,usize>, n: usize) -> usize {{ if (n == usize(0)) {{ let v = read(p); store(p, usize(0)); v }} else {{ f(p, {R1}) }} }}\n','let c = usize(3); let r = '+lw('c','e','let z1 = f(e, usize(1)); let z = f(e, usize(1)); if (z1 == usize(3)) { DIV(z) } else { usize(1) }')+'; ')
add('任','どの値も3だと本体から分かる',RV(3),'let z = f(usize(2)); let r = DIV(z); ')
add('良','戻り値を確かめて使う',RV(5),arr('let i = f(usize(2)); if (i < len(s)) { AT(s, i) } else { usize(0) }')+'assert(r == usize(3)); ')
# ---- 4. 呼ぶ側だけが知る事実を、定義の検査に使ってはいけない
add('悪','最初の引数は0でない',f'fn f(n: usize) -> usize {{ let z = n; let r = DIV(z); f(if (n == usize(0)) {{ usize(0) }} else {{ {R1} }}) }}\n','let r = f(usize(2)); ')
add('悪','添字が伸びて範囲の外に出る','fn f(s: span<read,usize>, i: usize) -> usize { let v = AT(s, i); if (i < usize(100)) { f(s, i + usize(1)) } else { v } }\n',A8+'let r = '+lr('g','z','f(array_span(z), usize(6))')+'; ')
add('悪','範囲が縮んで空になる',f'fn f(s: span<read,usize>, n: usize) -> usize {{ let i = usize(0); let v = AT(s, i); {N0} if (usize(0) < len(s)) {{ f(subspan(s, usize(1), len(s) - usize(1)), {R1}) }} else {{ v }} }} }}\n',A8+'let r = '+lr('g','z','f(subspan(array_span(z), usize(0), usize(1)), usize(3))')+'; ')
add('悪','引数どうしの関係がくずれる',f'fn f(i: usize, j: usize) -> usize {{ let k = if (i <= j) {{ usize(1) }} else {{ usize(0) }}; let z = k; let r = DIV(z); if (i < usize(9)) {{ f(i + usize(2), j) }} else {{ r }} }}\n','let r = f(usize(0), usize(3)); ')
add('悪','参照の先の値',f'fn f(p: ref<write,usize>, n: usize) -> usize {{ let z = read(p); let r = DIV(z); store(p, usize(0)); {N0} f(p, {R1}) }} }}\n','let c = usize(3); let r = '+lw('c','e','f(e, usize(2))')+'; ')
add('悪','互いに呼ぶ相手だけが悪い値を渡す',f'fn a(n: usize) -> usize {{ let z = n; let r = DIV(z); b(n) }}\nfn b(n: usize) -> usize {{ a(if (n == usize(0)) {{ usize(0) }} else {{ {R1} }}) }}\n','let r = a(usize(2)); ')
add('悪','良い呼び方の後に、悪い呼び方','fn f(n: usize, d: usize) -> usize { let z = d; let r = DIV(z); if (n == usize(0)) { r } else { f(n - usize(1), d) } }\n','let k = f(usize(1), usize(3)); let r = f(usize(1), usize(0)); ')
add('良','定義の中で確かめる','fn f(s: span<read,usize>, i: usize) -> usize { if (i < len(s)) { let v = AT(s, i); let k = f(s, i + usize(1)); if (k < usize(100)) { v + k } else { k } } else { usize(0) } }\n'.replace('{ v + k }','{ if (v < usize(100)) { v + k } else { k } }'),A8+'let r = '+lr('g','z','f(array_span(z), usize(5))')+'; assert(r == usize(9)); ')
# ---- 5. 輪の見つけ方。輪の中の割り算は、呼ぶ側の値だけなら正しく見える
CY=lambda c:f'fn f(n: usize) -> usize {{ let z = n; let r = DIV(z); {c} }}\n'
DN='if (n == usize(0)) { usize(0) } else { n - usize(1) }'
add('悪','引数の中の呼出し','fn f(n: usize) -> usize { if (n < usize(9)) { let z = n; let r = DIV(z); g(f(if (n == usize(0)) { usize(0) } else { n - usize(1) })) } else { n } }\nfn g(n: usize) -> usize { n }\n','let r = f(usize(2)); ')
add('悪','条件の中の呼出し',CY(f'if (f({DN}) == usize(0)) {{ usize(1) }} else {{ usize(2) }}'),'let r = f(usize(2)); ')
add('悪','くり返しの中の呼出し',CY(f'loop (i = usize(0)) {{ if (i < usize(2)) {{ let k = f({DN}); continue(i + usize(1)); }} else {{ break r; }} }}'),'let r = f(usize(2)); ')
add('悪','貸す本体の中の呼出し',CY(f'let c = n; loan_read(c) {{ |e| f({DN}) }}'),'let r = f(usize(2)); ')
add('悪','return の中の呼出し',CY(f'return f({DN});'),'let r = f(usize(2)); ')
add('悪','MATCHの腕の中の呼出し',CY(f'let o = if (n == usize(9)) {{ Option<usize>::None }} else {{ Option<usize>::Some({DN}) }}; match o {{ None => {{ usize(0) }}, Some(k) => {{ f(k) }}, }}'),'let r = f(usize(2)); ')
add('悪','3つの関数の輪',f'fn a(n: usize) -> usize {{ let z = n; let r = DIV(z); b({DN}) }}\nfn b(n: usize) -> usize {{ c(n) }}\nfn c(n: usize) -> usize {{ a(n) }}\n','let r = b(usize(2)); ')
add('悪','2つの輪、内側の結果が外の事実を変える',f'fn f(p: ref<write,usize>, n: usize) -> usize {{ store(p, usize(3)); let k = g(p, usize(2)); let z = read(p); let r = DIV(z); {N0} f(p, {R1}) }} }}\nfn g(p: ref<write,usize>, n: usize) -> usize {{ if (n == usize(0)) {{ store(p, usize(0)); usize(0) }} else {{ g(p, {R1}) }} }}\n','let c = usize(3); let r = '+lw('c','e','f(e, usize(1))')+'; ')
add('良','2つの輪',f'fn f(n: usize) -> usize {{ let k = g(n); if (n == usize(0)) {{ usize(4) }} else {{ f({R1}) }} }}\nfn g(n: usize) -> usize {{ {N0} g({R1}) }} }}\n','let r = f(usize(2)); assert(r == usize(4)); ')
add('良','3つの関数の輪、四則の式のような形',f'fn a(n: usize) -> usize {{ let k = b(n); if (k < usize(100)) {{ k + usize(1) }} else {{ k }} }}\nfn b(n: usize) -> usize {{ c(n) }}\nfn c(n: usize) -> usize {{ {N0} a({R1}) }} }}\n','let r = a(usize(2)); assert(r == usize(3)); ')
add('良','export(c) の関数が輪に入る',f'export(c) fn f(n: usize) -> usize {{ if (n == usize(0)) {{ usize(4) }} else {{ f({R1}) }} }}\n','let r = f(usize(2)); assert(r == usize(4)); ')
# ---- 6. 持ち主。関数の中だけで使うなら下限の中
HA=lambda k,b,e='unit':f'match try_heap_array<usize>(usize({k})) {{ None => {{ {e} }}, Some(h) => {{ {b} }}, }}'
SUMF=f'fn f(s: span<read,usize>, n: usize) -> usize {{ {N0} '+HA(4,f'let k = loan_read(h) {{ |e| f(array_span(e), {R1}) }}; release_heap(h); k','usize(0)')+' } }\n'
add('良','中で確保し、貸して、解放する',SUMF,A8+'let r = '+lr('g','z','f(array_span(z), usize(2))')+'; assert(r == usize(0)); ')
add('悪','中で確保し、1つの出口で解放を忘れる',SUMF.replace('release_heap(h); k','if (k == usize(1)) { return k; } else { unit }; release_heap(h); k'),A8+'let r = '+lr('g','z','f(array_span(z), usize(2))')+'; ')
TX='struct T { data: HeapArray<usize>, used: usize }\nfn shrink(t: ref<write,T>) -> unit { '+HA(1,'release_heap(replace(t@data, h)); unit')+' }\n'
TIN=lambda b:TX+f'fn f(n: usize) -> usize {{ {N0} '+HA(8,'let t = T { data: h, used: usize(0) }; let k = loan_write(t) { |w| '+b+' }; let T { data, used } = t; release_heap(data); k','usize(0)')+' } }\n'
add('悪','中の持ち主、入替えの前の範囲を再帰の後で使う',TIN(f'let s = array_span(w@data); if (usize(7) < len(s)) {{ shrink(w); let k = f({R1}); let i = usize(7); AT(s, i) }} else {{ usize(0) }}'),'let r = f(usize(1)); ')
add('良','中の持ち主、入れ替えて範囲を取り直す',TIN(f'shrink(w); let k = f({R1}); let s = array_span(w@data); let i = usize(0); if (i < len(s)) {{ AT(s, i) }} else {{ usize(0) }}'),'let r = f(usize(2)); assert(r == usize(0)); ')
# ---- 7. 下限の外の形。同じ診断で断る
OUTM=lambda b:HA(8,'let t = T { data: h, used: usize(0) }; '+b+' let T { data, used } = t; release_heap(data); unit')+'; '
FT=TX+f'fn f(t: ref<write,T>, n: usize) -> unit {{ if (n == usize(0)) {{ shrink(t); unit }} else {{ f(t, {R1}) }} }}\n'
add('外悪','入替えを起こす再帰、呼ぶ側の範囲が切れる',FT,OUTM('let r = '+lw('t','w','let s = array_span(w@data); if (usize(7) < len(s)) { f(w, usize(1)); let i = usize(7); AT(s, i) } else { usize(0) }')+';'))
add('外悪','入替えを起こす再帰、元の長さが残る',FT,OUTM('let r = '+lw('t','w','if (usize(7) < len(array_span(w@data))) { f(w, usize(1)); let s = array_span(w@data); let i = usize(7); AT(s, i) } else { usize(0) }')+';'))
add('外','持ち主への ref、入替えは無い',TX+f'fn f(t: ref<read,T>, n: usize) -> usize {{ if (n == usize(0)) {{ len(array_span(t@data)) }} else {{ f(t, {R1}) }} }}\n',OUTM('let r = '+lr('t','w','f(w, usize(1))')+';'))
add('外','ref<write,HeapArray<T>>',f'fn f(t: ref<write,HeapArray<usize>>, n: usize) -> usize {{ if (n == usize(0)) {{ len(array_span(t)) }} else {{ f(t, {R1}) }} }}\n',HA(8,'let t = h; let r = '+lw('t','w','f(w, usize(1))')+'; release_heap(t); unit')+'; ')
add('外','持ち主の値を渡して返す',f'fn f(h: HeapArray<usize>, n: usize) -> HeapArray<usize> {{ if (n == usize(0)) {{ h }} else {{ f(h, {R1}) }} }}\n',HA(8,'let t = f(h, usize(1)); release_heap(t); unit')+'; ')
ND='struct Node { next: Option<ptr<Node>>, v: usize }\n'
nd=lambda b:'match try_allocate_one<Node>() { None => { unit }, Some(w1) => { let OneBacking { allocation: a, raw } = w1; let s = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) { |x| initialize(s, Node { next: Option<ptr<Node>>::None, v: usize(3) }, x) }; '+b+' unit }, }; '
FIN='let k = loan_exclusive_read(d) { |x| destroy(p, x) }; let f1 = erase_slot<Node>(k); '
END='finalize_domain(d); deallocate(a, f1); '
PF=ND+f'fn f(p: ptr<Node>, d: ref<read,LifetimeDomain>, n: usize) -> usize {{ if (n == usize(0)) {{ let r = ref_from_ptr(read, p, d); read(r@v) }} else {{ f(p, d, {R1}) }} }}\n'
add('外','ptr を渡す',PF,nd('let r = '+lr('d','x','f(p, x, usize(1))')+'; '+FIN+END))
add('外悪','ptr を渡す、対象はもう死んでいる',PF,nd(FIN+'let r = '+lr('d','x','f(p, x, usize(1))')+'; '+END))
add('外','ptr の欄を持つ積への ref',ND+f'fn f(q: ref<write,Node>, n: usize) -> usize {{ if (n == usize(0)) {{ store(q@next, Option<ptr<Node>>::None); read(q@v) }} else {{ f(q, {R1}) }} }}\n',nd('let r = '+lw('d','x','let q = ref_from_ptr(write, p, x); f(q, usize(1))').replace('loan_write(d)','loan_read(d)')+'; '+FIN+END))
add('外','ptr を Copy の値として渡す',ND+f'fn f(q: Option<ptr<Node>>, n: usize) -> usize {{ if (n == usize(0)) {{ usize(4) }} else {{ f(q, {R1}) }} }}\n',nd('let r = f(Option<ptr<Node>>::Some(p), usize(1)); '+FIN+END))
add('外','LifetimeDomain への ref だけ',f'fn f(d: ref<read,LifetimeDomain>, n: usize) -> usize {{ if (n == usize(0)) {{ usize(4) }} else {{ f(d, {R1}) }} }}\n','let d = lifetime_domain(); let r = '+lr('d','x','f(x, usize(1))')+'; finalize_domain(d); ')
add('外','結果が ref',W+f'fn f(p: ref<write,W>, q: ref<write,W>, n: usize) -> ref<write,W> {{ if (n == usize(0)) {{ q }} else {{ f(p, q, {R1}) }} }}\n',two('let e = f(x, y, usize(1)); read(e@size)'))
add('外悪','結果が ref、どちらを指すか取り違える',W+f'fn f(p: ref<write,W>, q: ref<write,W>, n: usize) -> ref<write,W> {{ if (n == usize(0)) {{ q }} else {{ f(p, q, {R1}) }} }}\n',two('store(y@size, usize(3)); let e = f(x, y, usize(1)); store(e@size, usize(0)); let z = read(y@size); DIV(z)'))
add('外','結果が span',f'fn f(s: span<read,usize>, n: usize) -> span<read,usize> {{ if (n == usize(0)) {{ s }} else {{ f(s, {R1}) }} }}\n',A8+'let r = '+lr('g','z','len(f(array_span(z), usize(1)))')+'; ')
add('外','結果が Option の中の span',f'fn f(s: span<read,usize>, n: usize) -> Option<span<read,usize>> {{ if (n == usize(0)) {{ Option<span<read,usize>>::Some(s) }} else {{ f(s, {R1}) }} }}\n',A8+'let r = '+lr('g','z','match f(array_span(z), usize(1)) { None => { usize(0) }, Some(t) => { len(t) }, }')+'; ')
add('外','輪の1つだけが形の外',W+f'fn a(n: usize) -> usize {{ let d = lifetime_domain(); let k = loan_read(d) {{ |x| b(x, n) }}; finalize_domain(d); k }}\nfn b(d: ref<read,LifetimeDomain>, n: usize) -> usize {{ {N0} a({R1}) }} }}\n','let r = a(usize(1)); ')
# ---- 8. Cから戻る輪。Pankの図には輪が無いので、今と同じ扱い（受理する。深さは守れない、と書くだけ）
# depth.py の「Cから戻る輪」で動かす
ERR=re.compile(r'\[([A-Z0-9-]+)\]:')
def exp(t,probe):
    if probe:
        t=re.sub(r'DIV\((\w+)\)',r'{ assert(\1 != usize(0)); usize(9) / \1 }',t)
        return re.sub(r'AT\((\w+), (\w+)\)',r'{ assert(\2 < len(\1)); read(element(\1, \2)) }',t)
    return re.sub(r'AT\((\w+), (\w+)\)',r'read(element(\1, \2))',re.sub(r'DIV\((\w+)\)',r'usize(9) / \1',t))
def split(d):
    H=[];F=[]
    for l in d.splitlines():
        m=re.match(r'(?:export\(c\) )?fn (\w+)\((.*?)\) -> (.*?) \{',l)
        if m: F.append((m[1],l,m[3]))
        else: H.append(l)
    return H,F
def cyc(F):
    E={n:{m for m,_,_ in F if re.search(rf'\b{m}\(',l.split(' -> ',1)[1])} for n,l,_ in F}
    def reach(a):
        s=set(); w=list(E[a])
        while w:
            x=w.pop()
            if x not in s: s.add(x); w+=E[x]
        return s
    return {n for n in E if n in reach(n)}
DEF={'usize':'usize(0)','unit':'unit','bool':'false','W':'W { size: usize(1), other: usize(1) }','Option<usize>':'Option<usize>::None'}
def unroll(d,m,K):    # 輪の関数を K 段に開く。最後の段に来たら assert で止まる
    H,F=split(d); C=cyc(F); out=H[:]
    ren=lambda t,k:re.sub(r'\b('+'|'.join(sorted(C))+r')\(',lambda x:f'{x[1]}_{k}(',t) if C else t
    for n,l,t in F:
        if n not in C: out.append(ren(l,0)); continue
        head,body=re.match(r'(.*? -> .*?) (\{.*)',l).groups(); a,b=head.split(f'{n}(',1); a=a.replace('export(c) ','')
        for k in range(K): out.append(f'{a}{n}_{k}({b} {ren(body,k+1)}')
        if t not in DEF: return None,C
        out.append(f'{a}{n}_{K}({b} {{ assert(false); {DEF[t]} }}')
    return '\n'.join(out)+'\nfn main() -> unit { '+ren(m,0)+'unit }\n',C
def run(k,t,ex=True):
    with tempfile.TemporaryDirectory() as d:
        p=d+'/a.nl'; open(p,'w').write(t); q=subprocess.run([k,'--check',p],capture_output=True,text=True,timeout=60)
        if q.returncode: m=ERR.search(q.stderr); return ('断る',m[1] if m else q.stderr[-200:],q.stderr)
        if not ex: return ('受理','')
        q=subprocess.run([k,p],capture_output=True,text=True,timeout=60)
        if q.returncode: return ('Cにならない',q.stderr[-200:])
        open(d+'/a.c','w').write(q.stdout)
        q=subprocess.run(['gcc-14','-w','-std=c17','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/a'],capture_output=True,text=True)
        if q.returncode: return ('gccが断る',q.stderr[:300])
        q=subprocess.run([d+'/a'],capture_output=True,text=True,timeout=20)
        return ('動く','') if q.returncode==0 else ('止まる',(q.stderr or str(q.returncode))[:160])
REC='P11-RECURSIVE-ANALYSIS-PRECISION'; STATIC={'P5-SCOPE-OBLIGATION','HEAP-ARRAY-IN-USE','P3-STALE-POINTER'}; H=os.path.dirname(os.path.abspath(__file__)); now={}
def main():
    old=dict(l.rstrip('\n').split('\t') for l in open(H+'/base.tsv')) if '--base' not in sys.argv else {}
    k=sys.argv[1]; base='--base' in sys.argv; only=[a[2:] for a in sys.argv if a.startswith('n=')]
    def one(c):
        kind,n,d,m=c; full=exp(d,0)+'fn main() -> unit { '+exp(m,0)+'unit }\n'; why=[]; r=run(k,full)
        if not base:
            bad={'悪':r[0]!='断る','良':r[0]!='動く','外':r[1]!=old.get(f'{kind} {n}'),'任':r[0] not in('断る','動く')}[kind[0]]
            return kind,n,r[:2],bad
        if r[0]!='断る': why.append(('そのまま',)+r[:2])
        now[f'{kind} {n}']=r[1]
        u,C=unroll(exp(d,1),exp(m,1),9)
        if not C: why.append('輪が無い')
        if kind[0]=='外' and (r[1]!=REC or not u or 'LifetimeDomain への' in n): return kind,n,why,bool(why)    # 今も別の理由で断る形と、写しを作れない型。符号は base.tsv に固定する
        w=run(k,u); want='止まる' if '悪' in kind else '動く'
        if want=='止まる' and w[1] in STATIC: pass    # 持ち主の誤りは、写しでも検査が断る。前に assert は置けない
        elif w[0]!=want: why.append(('写し',)+w[:2])
        elif want=='止まる' and 'ssert' not in w[1]: why.append(('止まり方',w[1]))
        x=run(k,unroll(exp(d,0),exp(m,0),9)[0],False)
        if '悪' in kind and x[0]!='断る': why.append(('開いた悪が通る',)+x[:2])
        if kind[0] in '良外' and '悪' not in kind and x[0]!='受理': why.append(('開いた良が通らない',)+x[:2])
        return kind,n,why,bool(why)
    with ThreadPoolExecutor(4) as p: R=list(p.map(one,[c for c in L if not only or any(o in c[1] for o in only)]))
    for kind,n,r,b in R:
        if b or '-v' in sys.argv: print('!!!' if b else '   ',kind,n,r)
    print({x:sum(r[0]==x for r in R) for x in dict.fromkeys(r[0] for r in R)},'合わない',sum(r[3] for r in R))
    if base and not only: open(H+'/base.tsv','w').writelines(f'{a}\t{now[a]}\n' for a in sorted(now))
if __name__=='__main__': main()
