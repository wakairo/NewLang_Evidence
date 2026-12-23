struct T { a: u8, b: usize }
struct N { t: T, c: u8 }
sum S { A, B(u8) }
sum R { Ok(T), No }
fn mk(a: u8) -> T { T { a: a, b: usize(1) } }
fn mr(a: u8) -> R { if (a < u8(3)) { R::Ok(T { a: a, b: usize(1) }) } else { R::No } }
fn ms(a: u8) -> S { if (a < u8(3)) { S::B(a) } else { S::A } }
fn f(n: usize, x: u8) -> unit { let a = Array<u8, 3>{x, x, x}; loan_write(a) { |r| let e = element(array_span(r), usize(1)); loop (i = usize(0)) { if (i < n) { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; continue(i + usize(1)); } else { break unit; } }; store(e, x) }; unit }
fn main() -> unit { f(usize(3), u8(1)); unit }
