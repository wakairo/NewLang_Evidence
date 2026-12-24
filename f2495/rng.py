# 範囲の事実が消える条件の対。bad は与えた入力で範囲外か桁あふれ、ok は同じ形で正しい。候補を見る前に固定。
import sys; from lib import *
SZ=int(os.environ.get('SZ','4'))
def U(s): return re.sub(r'(?<![\w<(])(\d+)(?![\w)>])',r'usize(\1)',s)
R=lambda k:f"loan_read(a) {{ |r| read(element(array_span(r), {k})) }}"
RT=lambda k:f"{{ let qq = {k}; assert(qq < N); {R('qq')} }}"
PRE="""struct P { a: usize, b: usize }
fn put(w: ref<write,usize>, v: usize) -> unit { store(w, v) }
fn look(w: ref<read,usize>) -> usize { read(w) }
fn same(v: usize) -> usize { v }
fn clampall(on: bool, i: usize) -> usize { if (on) { return Z; } else { unit }; if (i < N) { i } else { Z } }
fn clampone(on: bool, i: usize) -> usize { if (on) { return i; } else { unit }; if (i < N) { i } else { Z } }
fn add(i: usize, j: usize) -> usize { if (i <= N) { if (j <= N) { i + j } else { Z } } else { Z } }
"""
# name: (bad, ok, (i,j,on)); @k@ は a[k]
T={
'cell-store':("let c = i; if (c < N) { loan_write(c) { |w| store(w, j) }; @c@ } else { u8(0) }","let c = i; if (c < N) { let v = c; loan_write(c) { |w| store(w, j) }; @v@ } else { u8(0) }",(0,99,1)),
'alias-ref':("let c = i; loan_write(c) { |w| loan_write(c) { |u| if (read(w) < N) { store(u, j); let v = read(w); @v@ } else { u8(0) } } }","let c = i; loan_write(c) { |w| loan_write(c) { |u| if (read(w) < N) { let v = read(w); store(u, j); @v@ } else { u8(0) } } }",(0,99,1)),
'call-write':("let c = i; if (c < N) { loan_write(c) { |w| put(w, j) }; @c@ } else { u8(0) }","let c = i; if (c < N) { loan_read(c) { |w| look(w) }; @c@ } else { u8(0) }",(0,99,1)),
'field':("let p = P { a: i, b: j }; if (p@a < N) { loan_write(p) { |w| store(w@a, j) }; let v = p@a; @v@ } else { u8(0) }","let p = P { a: i, b: j }; if (p@a < N) { loan_write(p) { |w| store(w@b, j) }; let v = p@a; @v@ } else { u8(0) }",(0,99,1)),
'whole':("let p = P { a: i, b: j }; if (p@a < N) { loan_write(p) { |w| store(w, P { a: j, b: i }) }; let v = p@a; @v@ } else { u8(0) }","let p = P { a: i, b: j }; if (p@a < N) { loan_write(p) { |w| store(w, P { a: Z, b: j }) }; let v = p@a; @v@ } else { u8(0) }",(0,99,1)),
'branch-store':("let c = i; if (c < N) { if (on) { loan_write(c) { |w| store(w, j) } } else { unit }; @c@ } else { u8(0) }","let c = i; if (c < N) { if (on) { loan_write(c) { |w| store(w, Z) } } else { unit }; @c@ } else { u8(0) }",(0,99,1)),
'join-one-arm':("let k = if (on) { j } else { if (i < N) { i } else { Z } }; @k@","let k = if (on) { Z } else { if (i < N) { i } else { Z } }; @k@",(0,99,1)),
'join-forget-guard':("if (on) { unit } else { assert(i < N); unit }; @i@","if (on) { assert(i < N); unit } else { assert(i < N); unit }; @i@",(99,0,1),(0,0,1)),
'join-cross':("if (i < N) { if (on) { @i@ } else { @j@ } } else { u8(0) }","if (i < N) { if (j < N) { if (on) { @i@ } else { @j@ } } else { u8(0) } } else { u8(0) }",(0,99,0)),
'loop-param':("if (i < N) { loop (k = i) { let z = @k@; if (z == u8(77)) { break z; } else { if (k < usize(200)) { continue(k + usize(1)); } else { break z; } } } } else { u8(0) }","if (i < N) { loop (k = i) { if (k < N) { let z = @k@; if (z == u8(77)) { break z; } else { continue(k + usize(1)); } } else { break u8(0); } } } else { u8(0) }",(0,0,1)),
'loop-outer-cell':("let c = i; if (c < N) { loop (k = Z) { if (k < N) { let z = @c@; loan_write(c) { |w| store(w, j) }; if (z == u8(77)) { break z; } else { continue(k + usize(1)); } } else { break u8(0); } } } else { u8(0) }","let c = i; if (c < N) { loop (k = Z) { if (k < N) { let z = @c@; loan_write(c) { |w| store(w, Z) }; if (z == u8(77)) { break z; } else { continue(k + usize(1)); } } else { break u8(0); } } } else { u8(0) }",(0,99,1)),
'loop-outer-value':("loop (k = Z) { if (k < N) { let z = @i@; break z; } else { break u8(0); } }","if (i < N) { loop (k = Z) { if (k < N) { let z = @i@; if (z == u8(77)) { break z; } else { continue(k + usize(1)); } } else { break u8(0); } } } else { u8(0) }",(99,0,1)),
'loop-break':("let e = loop (k = Z) { if (k < N) { if (on) { continue(k + usize(1)); } else { break k; } } else { break k; } }; @e@","let e = loop (k = Z) { if (k < N) { if (on) { continue(k + usize(1)); } else { break k; } } else { break Z; } }; @e@",(0,0,1)),
'return-one':("let k = clampone(on, i); @k@","let k = clampall(on, i); @k@",(99,0,1)),
'two-calls':("if (i < N) { let p = same(i); let q = same(j); @q@ } else { u8(0) }","if (i < N) { let p = same(i); let q = same(j); @p@ } else { u8(0) }",(0,99,1)),
'helper-sum':("let k = add(i, j); @k@","let k = add(i, j); if (k < N) { @k@ } else { u8(0) }",(3,3,1)),
'sum-order':("let z = i + j; if (z < N) { let k = i + j; @k@ } else { u8(0) }","if (i <= N) { let q = N - i; if (j < q) { let k = i + j; @k@ } else { u8(0) } } else { u8(0) }",(1,18446744073709551615,1)),
'sum-swapped':("if (i <= N) { let q = N - i; if (j <= q) { let k = i + j; @k@ } else { u8(0) } } else { u8(0) }","if (j <= N) { let q = N - j; if (i < q) { let k = i + j; @k@ } else { u8(0) } } else { u8(0) }",('N',0,1)),
'difference':("if (j <= N) { let n = j - i; if (Z < n) { @i@ } else { u8(0) } } else { u8(0) }","if (j <= N) { if (i <= j) { let n = j - i; if (Z < n) { @i@ } else { u8(0) } } else { u8(0) } } else { u8(0) }",(99,2,1)),
'or':("if (i < N || on) { @i@ } else { u8(0) }","if (i < N && on) { @i@ } else { u8(0) }",(99,0,1)),
'else-and':("if (N <= i && on) { u8(0) } else { @i@ }","if (N <= i || on) { u8(0) } else { @i@ }",(99,0,0)),
'equal':("if (i != j && j < N) { @i@ } else { u8(0) }","if (i == j && j < N) { @i@ } else { u8(0) }",(99,0,1)),
'transitive':("if (i <= j && j <= N) { @i@ } else { u8(0) }","if (i < j && j <= N) { @i@ } else { u8(0) }",('N','N',1)),
'shadow':("if (i < N) { let v = { let i = j; i }; @v@ } else { u8(0) }","if (i < N) { let v = { let j = i; j }; @v@ } else { u8(0) }",(0,99,1)),
'arg-order':("let c = i; if (c < N) { let v = { loan_write(c) { |w| store(w, j) }; c }; @v@ } else { u8(0) }","let c = i; if (c < N) { let v = { let o = c; loan_write(c) { |w| store(w, j) }; o }; @v@ } else { u8(0) }",(0,99,1)),
}
S={ # span。@なし
'sub-count':("if (i <= N && j <= N) { subspan(v, i, j); u8(0) } else { u8(0) }","if (i <= N) { let q = N - i; if (j <= q) { subspan(v, i, j); u8(0) } else { u8(0) } } else { u8(0) }",('N','N',1)),
'sub-parent-len':("if (j <= N) { let t = subspan(v, usize(0), j); if (i < len(v)) { read(element(t, i)) } else { u8(0) } } else { u8(0) }","if (j <= N) { let t = subspan(v, usize(0), j); if (i < len(t)) { read(element(t, i)) } else { u8(0) } } else { u8(0) }",(1,0,1)),
'sub-choose':("if (i < N) { let t = subspan(v, i, usize(1)); let u = subspan(v, i, usize(0)); if (Z < len(t)) { read(element(u, Z)) } else { u8(0) } } else { u8(0) }","if (i < N) { let t = subspan(v, i, usize(1)); let u = subspan(v, i, usize(0)); if (Z < len(t)) { read(element(t, Z)) } else { u8(0) } } else { u8(0) }",(0,0,1)),
}
def expand(b,at): 
    b=re.sub(r'@(\w+)@',lambda m:at(m.group(1)),b); return re.sub(r'\bN\b',f'usize({SZ})',re.sub(r'\bZ\b','usize(0)',b))
def prog(b,inp,at=R,span=False):
    i,j,on=[SZ if x=='N' else x for x in inp]
    if span: b=f"loan_read(a) {{ |r| let v = array_span(r); {b} }}"
    f=f"fn f(x: Array<u8,{SZ}>, i: usize, j: usize, on: bool) -> u8 {{ let a = x; {b} }}\n"
    return expand(PRE+f,at)+f"fn main() -> unit {{ let r = f(Array<u8,{SZ}>{{{', '.join(f'u8({k%50})' for k in range(SZ))}}}, usize({i}), usize({j}), {'true' if on else 'false'}); unit }}\n"
def cases():
    C={}
    for n,(b,o,inp,*g) in T.items(): C[n+'/bad']=prog(b,inp); C[n+'/ok']=prog(o,g[0] if g else inp); C[n+'/witness']=prog(b,inp,RT)
    for n,(b,o,inp) in S.items(): C[n+'/bad']=prog(b,inp,span=True); C[n+'/ok']=prog(o,inp,span=True)
    return C
if __name__=='__main__': go(cases(),limit=0)
