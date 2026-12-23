struct T { a: u8, b: usize }
struct N { t: T, c: u8 }
sum S { A, B(u8) }
sum R { Ok(T), No }
fn mk(a: u8) -> T { T { a: a, b: usize(1) } }
fn mr(a: u8) -> R { if (a < u8(3)) { R::Ok(T { a: a, b: usize(1) }) } else { R::No } }
fn ms(a: u8) -> S { if (a < u8(3)) { S::B(a) } else { S::A } }
fn f(n: usize, x: u8) -> unit { match try_allocate_one<S>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let s = into_slot<S>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s, S::B(x), z) }; loop (i = usize(0)) { if (i < n) { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; continue(i + usize(1)); } else { break unit; } }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<S>(e); finalize_domain(d); deallocate(allocation, k); unit }, }; unit }
fn main() -> unit { f(usize(3), u8(1)); unit }
