struct T { a: u8, b: usize }
struct N { t: T, c: u8 }
sum S { A, B(u8) }
sum R { Ok(T), No }
fn mk(a: u8) -> T { T { a: a, b: usize(1) } }
fn mr(a: u8) -> R { if (a < u8(3)) { R::Ok(T { a: a, b: usize(1) }) } else { R::No } }
fn ms(a: u8) -> S { if (a < u8(3)) { S::B(a) } else { S::A } }
fn f(n: usize, x: u8) -> unit { let s = Array<T, 2>{mk(x), mk(x)}; let out = loop (i = usize(0), t = loan_read(s) { |r| read(element(array_span(r), usize(1))) }) { if (i < n) { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; continue(i + usize(1), t); } else { break t; } }; unit }
fn main() -> unit { f(usize(3), u8(1)); unit }
