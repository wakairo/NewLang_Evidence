. ./t.sh
for k in 8 16 32 64; do
E="$(python3 -c "
x=1
for _ in range(70): x=(x*7%2**$k+3)%2**$k
print(x)")"
B="let p = acc * m$k(7); let q = p + m$k(3);"
t md$k "fn repeat(rounds: usize) -> unit { loop (i = usize(0), acc = m$k(1)) { if (i < rounds) { continue(i + usize(1), acc); } else { break unit; } } } fn main() -> unit { repeat(usize(3)); unit }"
t mw$k "fn repeat(rounds: usize) -> m$k { loop (i = usize(0), acc = m$k(1)) { if (i < rounds) { $B continue(i + usize(1), q); } else { break acc; } } } fn main() -> unit { let r = repeat(usize(70)); assert(r == m$k($E)); let s = repeat(usize(0)); assert(s == m$k(1)); unit }"
t mb$k "fn repeat(rounds: usize) -> m$k { loop (i = usize(0), acc = m$k(1)) { if (i < rounds) { $B continue(i + usize(1), q); } else { break acc; } } } fn main() -> unit { let r = repeat(usize(70)); assert(r == m$k(2)); unit }"
t ms$k "struct S { a: m$k } fn repeat(rounds: usize) -> m$k { loop (i = usize(0), t = S { a: m$k(1) }) { if (i < rounds) { let acc = t@a; $B continue(i + usize(1), S { a: q }); } else { let v = t@a; break v; } } } fn main() -> unit { let r = repeat(usize(70)); assert(r == m$k($E)); unit }"
t mo$k "fn main() -> unit { let r = loop (acc = m$k(250), i = u8(0)) { if (i < u8(9)) { continue(acc + acc, i + u8(1)); } else { break acc; } }; assert(r == m$k($(python3 -c "print(250*512%2**$k)"))); unit }"
t mz$k "fn f(n: usize) -> u8 { let r = loop (i = usize(0), acc = m$k(1)) { if (i < n) { continue(i + usize(1), acc + m$k(1)); } else { break acc; } }; assert(r == m$k(1)); u8(1) } fn main() -> unit { let r = f(usize(0)); unit }"
done
