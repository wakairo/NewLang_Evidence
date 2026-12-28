"""PR 2618：持ち主の欄を貸している間に持ち主を動かす、終わらせる、の手書きの組。python3 hand.py newlangc。悪は断り、良は通るはず"""
import sys,subprocess
H='struct B { d: LifetimeDomain, n: usize, m: usize }\nstruct I { u: usize, v: usize }\nstruct C { d: LifetimeDomain, i: I }\nsum S { E, P(I), Q(usize) }\nfn eat(b: B) -> usize { let B { d: d, n: n, m: m } = b; finalize_domain(d); n }\nfn wr(p: ref<write,usize>, q: ref<write,S>) -> usize { store(q, S::E); read(p) }\nfn two(p: ref<write,usize>, q: ref<read,usize>) -> usize { store(p, usize(1)); read(q) }\nfn mv(b: B) -> B { b }\n'
def f(b): return H+'fn main() -> unit { let b = B { d: lifetime_domain(), n: usize(4), m: usize(5) }; let c = C { d: lifetime_domain(), i: I { u: usize(1), v: usize(2) } }; let s = S::P(I { u: usize(1), v: usize(2) });\n '+b+' unit }\n'
E='let z = eat(b);'; EC=' let C { d: dc, i: ic } = c; finalize_domain(dc);'
T=[('良','貸して読む','let x = loan_read(b@n) { |r| read(r) };'+E+EC),
('悪','貸している間に渡す','let x = loan_read(b@n) { |r| let z = eat(b); read(r) };'+EC),
('悪','貸している間に渡し、読まない','loan_read(b@n) { |r| let z = eat(b); unit };'+EC),
('悪','貸している間に名前を移す','let x = loan_read(b@n) { |r| let e = b; let z = eat(e); read(r) };'+EC),
('悪','移して戻す','let x = loan_write(b@n) { |r| let e = mv(b); let z = eat(e); store(r, usize(1)); usize(0) };'+EC),
('悪','全体を貸して、欄のrefを残して渡す','let x = loan_read(b) { |r| let q = r@n; let z = eat(b); read(q) };'+EC),
('悪','中のstructの欄','let x = loan_read(c@i) { |r| let q = r@u;'+EC+' read(q) };'+E),
('良','中のstructの欄（後で終わらせる）','let x = loan_read(c@i) { |r| let q = r@u; read(q) };'+EC+E),
('悪','くり返しの2周目で使う','loop (i = usize(0)) { if (i < usize(2)) { let z = eat(b); continue(i + usize(1)); } else { break unit; } };'+EC),
('悪','くり返しの中で貸して渡す','loop (i = usize(0)) { if (i < usize(2)) { loan_write(b@n) { |r| let z = eat(b); store(r, i) }; continue(i + usize(1)); } else { break unit; } };'+EC),
('悪','片方の腕だけで終わらせる','if (b@n == usize(4)) { let z = eat(b); unit } else { unit };'+EC),
('悪','片方の腕で終わらせて後で読む','let k = b@n; if (k > usize(9)) { let z = eat(b); unit } else { let z = eat(b); unit }; let y = b@n;'+EC),
('良','両方の腕で終わらせる','let k = b@n; if (k > usize(9)) { let z = eat(b); unit } else { let z = eat(b); unit };'+EC),
('良','同じ欄の2つの貸出し（重なりは誤りではない。書いた値が読める）','let x = loan_write(b@n) { |r| loan_read(b@n) { |q| two(r, q) } }; assert(x == usize(1)); let y = b@n; let w = usize(1) - y;'+E+EC),
('悪','同じ欄の2つの貸出しで、前の値と思う','let x = loan_write(b@n) { |r| loan_read(b@n) { |q| two(r, q) } }; let w = x - usize(2);'+E+EC),
('悪','くり返しで変えた欄を、前の値と思う','loop (i = usize(0)) { if (i < usize(3)) { loan_write(b@n) { |r| store(r, i) }; continue(i + usize(1)); } else { break unit; } }; let y = b@n; let w = y - usize(3);'+E+EC),
('良','違う欄の2つの貸出し','let x = loan_write(b@n) { |r| loan_read(b@m) { |q| two(r, q) } };'+E+EC),
('悪','全体と欄','let x = loan_write(b) { |r| let v = B { d: lifetime_domain(), n: usize(1), m: usize(1) }; store(r, v); usize(0) };'+E+EC),
('悪','replaceで持ち主を入れ替えて捨てる','loan_write(b) { |r| let v = B { d: lifetime_domain(), n: usize(1), m: usize(1) }; let o = replace(r, v); unit };'+E+EC),
('悪','refを外へ','let r = loan_read(b@n) { |r| r }; let x = read(r);'+E+EC),
('悪','中身の欄を取って全体を書き換えて読む','let x = loan_write(s) { |r| match r { E => { usize(0) }, P(p) => { let q = p@u; store(r, S::Q(usize(3))); read(q) }, Q(t) => { usize(0) }, } };'+E+EC),
('悪','中身の欄を取って全体を書き換えて書く','loan_write(s) { |r| match r { E => { unit }, P(p) => { let q = p@u; store(r, S::Q(usize(3))); store(q, usize(1)) }, Q(t) => { unit }, } };'+E+EC),
('悪','同じ種類で書き換えて読む','let x = loan_write(s) { |r| match r { E => { usize(0) }, P(p) => { let q = p@u; store(r, S::P(I { u: usize(9), v: usize(9) })); read(q) }, Q(t) => { usize(0) }, } };'+E+EC),
('悪','関数の中で全体を書き換える','let x = loan_write(s) { |r| match r { E => { usize(0) }, P(p) => { wr(p@u, r) }, Q(t) => { usize(0) }, } };'+E+EC),
('悪','外の貸出しから書き換える','let x = loan_write(s) { |r| match r { E => { usize(0) }, P(p) => { let q = p@u; loan_write(s) { |w| store(w, S::E) }; read(q) }, Q(t) => { usize(0) }, } };'+E+EC),
('悪','replaceで書き換えて読む','let x = loan_write(s) { |r| match r { E => { usize(0) }, P(p) => { let q = p@u; let o = replace(r, S::E); read(q) }, Q(t) => { usize(0) }, } };'+E+EC),
('良','中身の全体を書いて欄を読む','let x = loan_write(s) { |r| match r { E => { usize(0) }, P(p) => { let q = p@u; store(p, I { u: usize(9), v: usize(9) }); let y = read(q); assert(y == usize(9)); y }, Q(t) => { usize(0) }, } };'+E+EC),
('悪','中身の全体を書いて古い値で引く','let x = loan_write(s) { |r| match r { E => { usize(0) }, P(p) => { let q = p@u; store(p, I { u: usize(9), v: usize(9) }); let y = read(q); usize(1) - y }, Q(t) => { usize(0) }, } };'+E+EC)]
n=0
for k,w,b in T:
    q=subprocess.run([sys.argv[1],'--check','/dev/stdin'],input=f(b),capture_output=True,text=True); ok=(q.returncode==0)==(k=='良'); n+=not ok
    print('' if ok else '!!!',k,w,'|',q.stderr.split('\n')[0].split(': ',1)[-1][:110])
print(len(T),'本、合わない',n)
