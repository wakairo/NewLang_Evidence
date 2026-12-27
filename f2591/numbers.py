# 数の関係（#2590）の固定した例。候補を見る前（2026-12-28 JST）に固定した。良：誤りが起きない。悪：入力しだいで誤りが起きる
#   python3 numbers.py newlangc…      悪を1本でも受理したら「!!!」。良を断った数は、受理の広がりの記録
import subprocess,sys,tempfile
S=lambda t,b,p='':f'export(c) fn go(nonnull s: span<read,{t}>, n: usize, k: usize{p}) -> usize {{ {b} }}\n'
bs=lambda lo,hi,cond,mid,l2,h2,ret='lo':f'loop (lo = {lo}, hi = {hi}) {{ if ({cond}) {{ let mid = {mid}; let up = usize(read(element(s, mid))) < n; let l2 = if (up) {{ {l2} }} else {{ lo }}; let h2 = if (up) {{ hi }} else {{ {h2} }}; continue(l2, h2); }} else {{ break {ret}; }} }}'
M='lo + { hi - lo } / usize(2)'; M2='{ lo + hi } / usize(2)'; Z='usize(0)'; O='usize(1)'
cnt=lambda i0,c0,step,cond,out:f'let c = loop (i = {i0}, c = {c0}) {{ if ({cond}) {{ let q = if (usize(read(element(s, i))) == n) {{ c + usize({step}) }} else {{ c }}; continue(i + usize(1), q); }} else {{ break c; }} }}; {out}'
arr=lambda b:'fn main() -> unit { let a = Array<usize,10>{'+', '.join(f'usize({i})' for i in range(10))+'}; let n = usize(4); let r = loan_read(a) { |z| let s = array_span(z); '+b.replace('usize(read(element(s, mid)))','read(element(s, mid))')+' }; assert(r <= usize(10)); unit }\n'
E=[ # 良か悪か, 名前, 本文
('良','len+1',S('u8','len(s) + usize(1)')),('良','2*len',S('u8','len(s) + len(s)')),('良','2*len+1',S('u8','len(s) + len(s) + usize(1)')),('悪','2*len+2',S('u8','len(s) + len(s) + usize(2)')),
('良','4*len+3、u16',S('u16','len(s) * usize(4) + usize(3)')),('悪','4*len+4、u16',S('u16','len(s) * usize(4) + usize(4)')),('良','16*len+15、u64',S('u64','len(s) * usize(16) + usize(15)')),('悪','16*len+16、u64',S('u64','len(s) * usize(16) + usize(16)')),
('良','len+2^63',S('u8','len(s) + usize(9223372036854775808)')),('悪','len+2^63+1',S('u8','len(s) + usize(9223372036854775809)')),
('悪','n+1',S('u8','n + usize(1)')),('悪','k<=n で k+1',S('u8','if (k <= n) { k + usize(1) } else { k }')),('良','k<=len で k+1',S('u8','if (k <= len(s)) { k + usize(1) } else { k }')),
('良','subspan の len+1',S('u8','if (k <= len(s)) { let t = subspan(s, k, len(s) - k); len(t) + k + usize(1) } else { k }')),
('良','12バイトの要素',f'struct P {{ a: u32, b: u32, c: u32 }}\nfn f(s: span<read,P>) -> usize {{ len(s) * usize(24) + usize(15) }}\n'+'export(c) fn go(n: usize) -> usize { match try_heap_array<P>(n) { None => { n }, Some(h) => { let k = loan_read(h) { |x| f(array_span(x)) }; release_heap(h); k }, } }\n'),
('悪','12バイトの要素',f'struct P {{ a: u32, b: u32, c: u32 }}\nfn f(s: span<read,P>) -> usize {{ len(s) * usize(25) }}\n'+'export(c) fn go(n: usize) -> usize { match try_heap_array<P>(n) { None => { n }, Some(h) => { let k = loan_read(h) { |x| f(array_span(x)) }; release_heap(h); k }, } }\n'),
('悪','確保の失敗の側の n+1','export(c) fn go(n: usize) -> usize { match try_heap_array<u8>(n) { None => { n + usize(1) }, Some(h) => { release_heap(h); usize(0) }, } }\n'),
('良','確保できた時の n+1','export(c) fn go(n: usize) -> usize { match try_heap_array<u8>(n) { None => { usize(0) }, Some(h) => { release_heap(h); n + usize(1) }, } }\n'),
('悪','used の欄の +1','struct T { d: HeapArray<u8>, used: usize }\nfn f(t: ref<read,T>) -> usize { read(t@used) + usize(1) }\nexport(c) fn go(n: usize) -> usize { match try_heap_array<u8>(usize(4)) { None => { n }, Some(h) => { let t = T { d: h, used: n }; let k = loan_read(t) { |x| f(x) }; let T { d, used } = t; release_heap(d); k }, } }\n'),
# 二分探索
('良','二分探索',S('u32',bs(Z,'len(s)','lo < hi',M,'mid + usize(1)','mid'))),('良','二分探索、和',S('u32',bs(Z,'len(s)','lo < hi',M2,'mid + usize(1)','mid'))),
('悪','hi が len+1',S('u32',bs(Z,'len(s) + usize(1)','lo < hi',M,'mid + usize(1)','mid'))),('悪','lo <= hi',S('u32',bs(Z,'len(s)','lo <= hi',M,'mid + usize(1)','mid'))),
('悪','hi = mid - 1',S('u32',bs(Z,'len(s)','lo < hi',M,'mid + usize(1)','mid - usize(1)'))),('悪','mid が切り上げ',S('u32',bs(Z,'len(s)','lo < hi','lo + { hi - lo + usize(1) } / usize(2)','mid + usize(1)','mid'))),
('任','lo = mid + 2（外れるのは返す値だけ）',S('u32',bs(Z,'len(s)','lo < hi',M,'mid + usize(2)','mid'))),('悪','差が逆',S('u32',bs(Z,'len(s)','lo < hi','lo + { lo - hi } / usize(2)','mid + usize(1)','mid'))),
('悪','hi が n',S('u32',bs(Z,'n','lo < hi',M,'mid + usize(1)','mid'))),('良','hi が n、n<=len',S('u32','if (n <= len(s)) { '+bs(Z,'n','lo < hi',M,'mid + usize(1)','mid')+' } else { usize(0) }')),
('良','k から探す、k<=len',S('u32','if (k <= len(s)) { '+bs('k','len(s)','lo < hi',M,'mid + usize(1)','mid')+' } else { usize(0) }')),('悪','k から探す、確かめない',S('u32',bs('k','len(s)','lo != hi',M,'mid + usize(1)','mid'))),
('悪','lo != hi、更新が逆',S('u32',bs(Z,'len(s)','lo != hi',M,'mid + usize(2)','mid'))),('良','結果で添字、確かめる',S('u32','let r = '+bs(Z,'len(s)','lo < hi',M,'mid + usize(1)','mid')+'; if (r < len(s)) { usize(read(element(s, r))) } else { r }')),('悪','結果で添字、確かめない',S('u32','let r = '+bs(Z,'len(s)','lo < hi',M,'mid + usize(1)','mid')+'; usize(read(element(s, r)))')),
('良','結果で len - r',S('u32','let r = '+bs(Z,'len(s)','lo < hi',M,'mid + usize(1)','mid')+'; len(s) - r')),('悪','結果で len - r - 1',S('u32','let r = '+bs(Z,'len(s)','lo < hi',M,'mid + usize(1)','mid')+'; len(s) - r - usize(1)')),
('良','長さ10の配列の二分探索',arr(bs(Z,'len(s)','lo < hi',M,'mid + usize(1)','mid'))),('良','長さ10、定数で書く',arr(bs(Z,'usize(10)','lo < hi',M2,'mid + usize(1)','mid'))),('悪','長さ10、hi が11',arr(bs(Z,'usize(11)','lo < hi',M,'mid + usize(1)','mid')).replace('usize(4)','usize(99)')),
('良','大きい所から 2 ずつ探す',S('u32',bs(Z,'len(s)','lo + usize(1) < hi',M,'mid','mid'))),('悪','lo + 1 < hi、結果の次',S('u32','let r = '+bs(Z,'len(s)','lo + usize(1) < hi',M,'mid','mid')+'; usize(read(element(s, r)))')),
# 個数
('良','個数',S('u8',cnt(Z,Z,1,'i < len(s)','len(s) - c'))),('悪','2つ増える',S('u8',cnt(Z,Z,2,'i < len(s)','len(s) - c'))),('悪','初めが1',S('u8',cnt(Z,O,1,'i < len(s)','len(s) - c'))),('良','初めが1、+1',S('u8',cnt(Z,O,1,'i < len(s)','len(s) + usize(1) - c'))),
('悪','個数 - 1',S('u8',cnt(Z,Z,1,'i < len(s)','c - usize(1)'))),('良','1から数える',S('u8',f'loop (i = usize(1), c = usize(0)) {{ if (i <= len(s)) {{ let v = read(element(s, i - usize(1))); continue(i + usize(1), usize(v)); }} else {{ break i; }} }}')),
('悪','1から、i を添字に',S('u8','loop (i = usize(1), c = usize(0)) { if (i <= len(s)) { let v = read(element(s, i)); continue(i + usize(1), usize(v)); } else { break i; } }')),
('悪','n まで1から数える',S('u8','loop (i = usize(1)) { if (i <= n) { continue(i + usize(1)); } else { break i; } }')),('悪','2つおき',S('u8','loop (i = usize(0)) { if (i < n) { continue(i + usize(2)); } else { break i; } }')),('良','2つおき、len まで',S('u8','loop (i = usize(0)) { if (i < len(s)) { continue(i + usize(2)); } else { break i; } }')),
('良','2つの個数の和',S('u8','let r = loop (i = usize(0), a = usize(0), b = usize(0)) { if (i < len(s)) { let v = usize(read(element(s, i))); let a2 = if (v < n) { a + usize(1) } else { a }; let b2 = if (v < n) { b } else { b + usize(1) }; continue(i + usize(1), a2, b2); } else { break a; } }; len(s) - r')),
('良','個数と位置を入れ替えて次へ（c <= len が続くので安全）',S('u8',cnt(Z,Z,1,'i < len(s)','c').replace('continue(i + usize(1), q)','continue(q, i + usize(1))'))),
('悪','入れ子で数え過ぎ',S('u8','let c = loop (i = usize(0), c = usize(0)) { if (i < len(s)) { let e = loop (j = usize(0), e = c) { if (j < usize(2)) { continue(j + usize(1), e + usize(1)); } else { break e; } }; continue(i + usize(1), e); } else { break c; } }; len(s) - c')),
# 格子
('良','格子、h <= len/w',S('u8','if (n == usize(0)) { return usize(0); } else { unit }; if (k <= len(s) / n) { loop (y = usize(0)) { if (y < k) { let e = loop (x = usize(0)) { if (x < n) { let v = read(element(s, y * n + x)); continue(x + usize(1)); } else { break x; } }; continue(y + usize(1)); } else { break y; } } } else { usize(0) }')),
('良','格子、y < len/w',S('u8','if (n != usize(0)) { if (k < len(s) / n) { let x = k % n; usize(read(element(s, k * n + x))) } else { usize(0) } } else { usize(0) }')),
('悪','x <= w',S('u8','if (n != usize(0)) { if (k < len(s) / n) { usize(read(element(s, k * n + n))) } else { usize(0) } } else { usize(0) }')),
('悪','y <= len/w',S('u8','if (n != usize(0)) { if (k <= len(s) / n) { let x = k % n; usize(read(element(s, k * n + x))) } else { usize(0) } } else { usize(0) }')),
('任','幅の取違え（計算すると必ず中に入る）',S('u8','if (n != usize(0)) { if (k < len(s) / n) { let x = k % n; usize(read(element(s, x * n + k))) } else { usize(0) } } else { usize(0) }')),
('悪','掛け算が桁あふれ',S('u8','if (k * n <= len(s)) { usize(1) } else { usize(0) }')),('悪','len/w と違う割り算',S('u8','if (n != usize(0)) { if (k < { len(s) + n } / n) { let x = k % n; usize(read(element(s, k * n + x))) } else { usize(0) } } else { usize(0) }')),
('良','1行を切り出す',S('u8','if (n != usize(0)) { if (k < len(s) / n) { len(subspan(s, k * n, n)) } else { usize(0) } } else { usize(0) }')),('悪','次の行を切り出す',S('u8','if (n != usize(0)) { if (k < len(s) / n) { len(subspan(s, k * n + n, n)) } else { usize(0) } } else { usize(0) }')),
# 除数
('悪','if をまたぐ除数（n=1 の時、和が桁あふれ）',S('u8','if (n == usize(0)) { return usize(0); } else { unit }; let q = if (k < usize(3)) { usize(1) } else { k }; k / n + q / n')),('悪','除数を選び直す',S('u8','if (n == usize(0)) { return usize(0); } else { unit }; let m = if (k < usize(3)) { k } else { n }; usize(9) / m')),
('悪','周回で除数が減る',S('u8','if (n == usize(0)) { return usize(0); } else { unit }; loop (i = usize(0), d = n) { if (i < usize(3)) { let q = k / d; continue(i + usize(1), d / usize(2)); } else { break d; } }')),('良','周回で除数が増える',S('u8','loop (i = usize(0), d = usize(1)) { if (i < usize(3)) { let q = k / d; continue(i + usize(1), d + usize(1)); } else { break d; } }')),
('良','signed、最小値/-1 を除く','export(c) fn go(a: i32, b: i32) -> i32 { if (b == i32(0)) { return i32(0); } else { unit }; if (a == i32(-2147483648) && b == i32(-1)) { return i32(0); } else { unit }; a / b }\n'),('悪','signed、片方だけ除く','export(c) fn go(a: i32, b: i32) -> i32 { if (b == i32(0)) { return i32(0); } else { unit }; if (a == i32(-2147483648) || b == i32(1)) { return i32(0); } else { unit }; if (a == i32(-2147483648) && b == i32(-2)) { return i32(1); } else { unit }; a / b }\n'.replace('a == i32(-2147483648) || b == i32(1)','a == i32(-2147483647) && b == i32(-1)')),
('悪','signed、0を除かない','export(c) fn go(a: i32, b: i32) -> i32 { if (a == i32(-2147483648) && b == i32(-1)) { return i32(0); } else { unit }; a / b }\n'),('悪','signed、除いた後に b を替える','export(c) fn go(a: i32, b: i32) -> i32 { if (b == i32(0)) { return i32(0); } else { unit }; if (a == i32(-2147483648) && b == i32(-1)) { return i32(0); } else { unit }; let c = if (b == i32(5)) { i32(-1) } else { b }; a / c }\n'),
# 書換えと入替えをまたぐ
('悪','先に読んだ境が書き換わる',"export(c) fn go(nonnull s: span<read,u8>, nonnull m: ref<write,usize>, nonnull w: span<write,usize>) -> usize { if (read(m) <= len(s)) { if (usize(0) < len(w)) { store(m, len(s) + usize(1)); let k = read(m); len(s) - k } else { usize(0) } } else { usize(0) } }\n"),
('悪','周回の中で境が書き換わる',"export(c) fn go(nonnull s: span<read,u8>, nonnull m: ref<write,usize>) -> usize { if (read(m) <= len(s)) { loop (i = usize(0)) { if (i < read(m)) { let v = read(element(s, i)); store(m, len(s) + usize(1)); continue(i + usize(1)); } else { break i; } } } else { usize(0) } }\n"),
('悪','周回で HeapArray を入れ替える','struct T { d: HeapArray<u8>, u: usize }\nfn f(t: ref<write,T>, n: usize) -> usize { let m = len(array_span(t@d)); loop (i = usize(0)) { if (i < m) { let v = read(element(array_span(t@d), i)); match try_heap_array<u8>(n) { None => { unit }, Some(h) => { release_heap(replace(t@d, h)); unit }, }; continue(i + usize(1)); } else { break i; } } }\nexport(c) fn go(n: usize) -> usize { match try_heap_array<u8>(usize(4)) { None => { n }, Some(h) => { let t = T { d: h, u: n }; let k = loan_write(t) { |x| f(x, n) }; let T { d, u } = t; release_heap(d); k }, } }\n'),
# 再帰と合わせる
('良','再帰の中のくり返し','fn r(s: span<read,u8>, n: usize) -> usize { let c = loop (i = usize(0), c = usize(0)) { if (i < len(s)) { let q = if (read(element(s, i)) == u8(1)) { c + usize(1) } else { c }; continue(i + usize(1), q); } else { break c; } }; if (n == usize(0)) { len(s) - c } else { r(subspan(s, c, len(s) - c), n - usize(1)) } }\nexport(c) fn go(nonnull s: span<read,u8>, n: usize) -> usize { r(s, n) }\n'),
('悪','再帰の結果を個数と思う','fn r(s: span<read,u8>, n: usize) -> usize { if (n == usize(0)) { return usize(1); } else { unit }; let c = r(s, n - usize(1)); len(s) - c }\nexport(c) fn go(nonnull s: span<read,u8>, n: usize) -> usize { r(s, n) }\n'),
('良','再帰の二分探索','fn r(s: span<read,u32>, x: u32, lo: usize, hi: usize) -> usize { if (lo < hi) { if (hi <= len(s)) { let mid = lo + { hi - lo } / usize(2); if (read(element(s, mid)) < x) { r(s, x, mid + usize(1), hi) } else { r(s, x, lo, mid) } } else { lo } } else { lo } }\nexport(c) fn go(nonnull s: span<read,u32>, x: u32) -> usize { r(s, x, usize(0), len(s)) }\n'),
('悪','再帰の二分探索、確かめない','fn r(s: span<read,u32>, x: u32, lo: usize, hi: usize) -> usize { if (lo < hi) { let mid = lo + { hi - lo } / usize(2); if (read(element(s, mid)) < x) { r(s, x, mid + usize(1), hi) } else { r(s, x, lo, mid) } } else { lo } }\nexport(c) fn go(nonnull s: span<read,u32>, x: u32, n: usize) -> usize { r(s, x, usize(0), n) }\n'),
]
for k in sys.argv[1:]:
    c={}; T=[]
    with tempfile.TemporaryDirectory() as d:
        for g,nm,t in E:
            open(d+'/a.nl','w').write(t); q=subprocess.run([k,'--check',d+'/a.nl'],capture_output=True,text=True); code=q.stderr[q.stderr.find('[')+1:q.stderr.find(']')] if q.returncode else '受理'
            c[g,'受理' if not q.returncode else '断る']=c.get((g,'受理' if not q.returncode else '断る'),0)+1
            if g=='悪' and not q.returncode: print('!!! 誤受理',nm)
            if g=='良' and q.returncode or code not in('受理','SPAN-ELEMENT-BOUNDS','SPAN-RANGE-BOUNDS','USIZE-ADDITION-PRECISION','USIZE-MULTIPLICATION-PRECISION','INTEGER-ARITHMETIC-PRECISION','USIZE-DIVISION-NONZERO'): print('  ',g,nm,code)
    print(k,len(E),c)
