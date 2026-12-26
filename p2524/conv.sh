N=$1
while IFS= read -r t; do echo "$t" > q.nl; o=$($N q.nl 2>e >q.c); r=$?; if [ $r = 0 ]; then gcc-14 -std=c17 -O1 -Wall -Wextra -Werror q.c -o q 2>/dev/null && ./q >/dev/null 2>&1; r="ok run=$?"; else r="$r $(grep -o '\[[A-Z0-9-]*\]' e | head -1)"; fi; echo "$r | $t" | cut -c1-230; done <<'T'
fn f(x: u8) -> byte { byte(x) } fn main() -> unit { let b = f(u8(3)); unit }
fn f(x: u8) -> byte { let b = byte(x); b } fn main() -> unit { let b = f(u8(3)); unit }
fn f(x: u8) -> byte { byte(x + u8(0)) } fn main() -> unit { let b = f(u8(3)); unit }
fn f(x: u8) -> bool { let b = byte(x); true } fn main() -> unit { let b = f(u8(3)); unit }
fn main() -> unit { let b = byte(u8(3)); unit }
fn f(s: span<write,byte>, x: u8) -> unit { if (usize(0) < len(s)) { store(element(s, usize(0)), byte(x)); unit } else { unit } } fn main() -> unit { let a = Array<byte,1>{byte(u8(1))}; loan_write(a) { |r| f(array_span(r), u8(9)) }; unit }
fn f(b: byte) -> u8 { u8(b) } fn main() -> unit { let b = f(byte(u8(3))); assert(b == u8(3)); unit }
fn f(b: byte) -> u8 { let x = u8(b); x } fn main() -> unit { let b = byte(u8(3)); let x = f(b); assert(x == u8(3)); unit }
fn f(b: byte) -> usize { usize(u8(b)) } fn main() -> unit { let b = byte(u8(3)); let x = f(b); assert(x == usize(3)); unit }
fn f(x: u8) -> u8 { u8(byte(x)) } fn main() -> unit { assert(f(u8(200)) == u8(200)); unit }
fn main() -> unit { let b = byte(u8(3)); let x = u8(b); assert(x == u8(3)); unit }
fn main() -> unit { let x = u8(byte(u8(3))); assert(x == u8(3)); unit }
struct P { b: byte } fn f(p: P) -> u8 { u8(p@b) } fn main() -> unit { assert(f(P { b: byte(u8(4)) }) == u8(4)); unit }
fn f(o: Option<byte>) -> u8 { match o { None => { u8(0) }, Some(b) => { u8(b) } } } fn main() -> unit { assert(f(Option<byte>::Some(byte(u8(4)))) == u8(4)); unit }
fn f(b: byte) -> bool { u8(b) < u8(10) } fn main() -> unit { assert(f(byte(u8(4)))); unit }
fn f(b: byte) -> u8 { if (u8(b) < u8(10)) { u8(b) + u8(1) } else { u8(0) } } fn main() -> unit { assert(f(byte(u8(4))) == u8(5)); unit }
fn f(b: byte) -> u8 { let x = u8(b); if (x < u8(10)) { x + u8(1) } else { u8(0) } } fn main() -> unit { assert(f(byte(u8(4))) == u8(5)); unit }
fn f(b: u8) -> u8 { u8(b) } fn main() -> unit { assert(f(u8(4)) == u8(4)); unit }
fn f(b: byte) -> usize { usize(b) } fn main() -> unit { unit }
fn f(b: byte) -> i8 { i8(b) } fn main() -> unit { unit }
fn f(b: usize) -> byte { byte(b) } fn main() -> unit { unit }
fn f(b: byte) -> byte { byte(b) } fn main() -> unit { unit }
fn f(b: bool) -> u8 { u8(b) } fn main() -> unit { unit }
fn f(b: byte) -> u8 { u8(b, b) } fn main() -> unit { unit }
fn u8(b: byte) -> bool { true } fn main() -> unit { unit }
fn f(s: span<read,byte>) -> u8 { if (usize(0) < len(s)) { u8(read(element(s, usize(0)))) } else { u8(0) } } fn main() -> unit { let a = Array<byte,1>{byte(u8(7))}; let x = loan_read(a) { |r| f(array_span(r)) }; assert(x == u8(7)); unit }
fn f(s: span<write,byte>) -> u8 { loop (i = usize(0), t = u8(0)) { if (i < len(s)) { let c = u8(read(element(s, i))); store(element(s, i), byte(t)); continue(i + usize(1), c); } else { break t; } } } fn main() -> unit { let a = Array<byte,3>{byte(u8(7)), byte(u8(8)), byte(u8(9))}; let x = loan_write(a) { |r| f(array_span(r)) }; assert(x == u8(9)); unit }
fn f(b: byte) -> usize { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; if (u8(b) < u8(4)) { let x = loan_read(a) { |r| read(element(array_span(r), usize(u8(b)))) }; usize(x) } else { usize(0) } } fn main() -> unit { assert(f(byte(u8(2))) == usize(3)); unit }
T
