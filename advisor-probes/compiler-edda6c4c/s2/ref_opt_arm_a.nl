struct T { a: u8, b: usize }
struct N { t: T, c: u8 }
sum S { A, B(u8) }
sum R { Ok(T), No }
fn mk(a: u8) -> T { T { a: a, b: usize(1) } }
fn mr(a: u8) -> R { if (a < u8(3)) { R::Ok(T { a: a, b: usize(1) }) } else { R::No } }
fn ms(a: u8) -> S { if (a < u8(3)) { S::B(a) } else { S::A } }
fn f(n: usize, o: ref<read, Option<u8>>) -> unit { match o { None => { loop (i = usize(0)) { if (i < n) { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; continue(i + usize(1)); } else { break unit; } }; unit }, Some(v) => { loop (i = usize(0)) { if (i < n) { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; continue(i + usize(1)); } else { break unit; } }; unit }, }; unit }
fn main() -> unit { let q = Option<u8>::Some(u8(1)); loan_read(q) { |r| f(usize(3), r) }; unit }
