struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn mk(a: u8) -> T { T { a: a, b: usize(1) } }
fn ms(a: u8) -> S { if (a < u8(3)) { S::B(a) } else { S::A } }
fn once(v: u32) -> u32 { match try_allocate_one<u32>() { None => { u32(0) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); v }, } }
fn f(n: usize, x: u8) -> unit { let d0 = lifetime_domain(); let d1 = lifetime_domain(); loop (i = usize(0)) { if (i < n) { match try_allocate_one<u32>() { None => { unit }, Some(g1) => { let OneBacking { allocation, raw } = g1; let a1 = allocation; let s1 = into_slot<u32>(raw); let d1 = lifetime_domain(); let p1 = loan_read(d1) { |z| initialize(s1, u32(4), z) };  let e1 = loan_exclusive_read(d1) { |z| destroy(p1, z) }; let k1 = erase_slot<u32>(e1); finalize_domain(d1); deallocate(a1, k1); unit }, }; match try_allocate_one<u32>() { None => { unit }, Some(g2) => { let OneBacking { allocation, raw } = g2; let a2 = allocation; let s2 = into_slot<u32>(raw); let d2 = lifetime_domain(); let p2 = loan_read(d2) { |z| initialize(s2, u32(6), z) };  let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let k2 = erase_slot<u32>(e2); finalize_domain(d2); deallocate(a2, k2); unit }, }; continue(i + usize(1)); } else { break unit; } }; finalize_domain(d1); finalize_domain(d0); unit }
fn main() -> unit { f(usize(0), u8(1)); f(usize(1), u8(5)); f(usize(3), u8(1)); unit }
