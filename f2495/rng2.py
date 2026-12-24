# 追加の対。Pの実装前の表と予測、Cの規則3つを読んだ後、候補の差分を見る前に固定。
from rng import *; import rng
T.clear(); S.clear()
ST=lambda k,v:f"loan_write(a) {{ |r| store(element(array_span(r), {k}), {v}) }}"
T.update({
# 規則1〜3：d = e - s
'rule2':("if (j <= N) { if (i <= j) { let d = j - i; let x = N - j; if (x <= d) { let k = i + x; @k@ } else { u8(0) } } else { u8(0) } } else { u8(0) }","if (j <= N) { if (i <= j) { let d = j - i; let x = N - j; if (x < d) { let k = i + x; @k@ } else { u8(0) } } else { u8(0) } } else { u8(0) }",('N','N',1),(1,'N',1)),
'rule-stale':("let c = i; if (j <= N) { if (c <= j) { let d = j - c; loan_write(c) { |w| store(w, j) }; if (Z < d) { let k = c + Z; @k@ } else { u8(0) } } else { u8(0) } } else { u8(0) }","let c = i; if (j <= N) { if (c <= j) { let o = c; let d = j - o; loan_write(c) { |w| store(w, j) }; if (Z < d) { let k = o + Z; @k@ } else { u8(0) } } else { u8(0) } } else { u8(0) }",(0,'N',1)),
'two-reads':("let c = i; let p = loan_read(c) { |w| read(w) }; loan_write(c) { |w| store(w, j) }; let q = loan_read(c) { |w| read(w) }; if (p < N) { @q@ } else { u8(0) }","let c = i; let p = loan_read(c) { |w| read(w) }; loan_write(c) { |w| store(w, j) }; let q = loan_read(c) { |w| read(w) }; if (p < N) { @p@ } else { u8(0) }",(0,99,1)),
'near-max':("if (N <= i) { let d = i - N; if (d < N) { let k = i - usize(1); @k@ } else { u8(0) } } else { u8(0) }","if (N <= i) { let d = i - N; if (d < N) { @d@ } else { u8(0) } } else { u8(0) }",(5 if SZ<=4 else SZ+1,0,1)),
'huge-const':("if (i <= usize(18446744073709551615)) { if (Z <= i) { @i@ } else { u8(0) } } else { u8(0) }","if (usize(18446744073709551614) < i) { u8(0) } else { if (i < N) { @i@ } else { u8(0) } }",(99,0,1)),
# 関数の中の片方の腕だけの確認
'callee-assert':("chk1(on, i); @i@","chk2(on, i); @i@",(99,0,0),(0,0,0)),
# 要素の入れ物を共有する時の、写しと枝の独立
'cow-copy':("let b = Array<usize,2>{Z, Z}; let c = b; loan_write(b) { |r| store(element(array_span(r), Z), j) }; let k = loan_read(b) { |r| read(element(array_span(r), Z)) }; @k@","let b = Array<usize,2>{Z, Z}; let c = b; loan_write(b) { |r| store(element(array_span(r), Z), j) }; let k = loan_read(c) { |r| read(element(array_span(r), Z)) }; @k@",(0,99,1)),
'cow-arm':("let b = Array<usize,2>{Z, Z}; if (on) { loan_write(b) { |r| store(element(array_span(r), Z), j) } } else { unit }; let k = loan_read(b) { |r| read(element(array_span(r), Z)) }; @k@","let b = Array<usize,2>{Z, Z}; if (on) { loan_write(b) { |r| store(element(array_span(r), usize(1)), j) } } else { unit }; let k = loan_read(b) { |r| read(element(array_span(r), Z)) }; @k@",(0,99,1)),
'cow-dyn':("let b = Array<usize,2>{Z, Z}; if (i < usize(2)) { loan_write(b) { |r| store(element(array_span(r), i), j) }; let k = loan_read(b) { |r| read(element(array_span(r), Z)) }; @k@ } else { u8(0) }","let b = Array<usize,2>{Z, Z}; if (i < usize(2)) { loan_write(b) { |r| store(element(array_span(r), i), usize(1)) }; let k = loan_read(b) { |r| read(element(array_span(r), Z)) }; @k@ } else { u8(0) }",(0,99,1)),
'cow-call':("let b = Array<usize,2>{Z, Z}; let c = setz(b, j); let k = loan_read(c) { |r| read(element(array_span(r), Z)) }; @k@","let b = Array<usize,2>{Z, Z}; let c = setz(b, j); let k = loan_read(b) { |r| read(element(array_span(r), Z)) }; @k@",(0,99,1)),
})
rng.PRE+="""fn chk1(on: bool, i: usize) -> unit { if (on) { assert(i < N); unit } else { unit } }
fn chk2(on: bool, i: usize) -> unit { if (on) { assert(i < N); unit } else { assert(i < N); unit } }
fn setz(x: Array<usize,2>, v: usize) -> Array<usize,2> { let y = x; loan_write(y) { |r| store(element(array_span(r), Z), v) }; y }
"""
if __name__=='__main__': go(cases(),limit=0)
