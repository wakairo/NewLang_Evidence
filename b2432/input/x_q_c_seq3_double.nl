struct Pair { a: u8, b: u8 }
fn main() -> unit {
match try_allocate_one<Pair>() { None => { unit }, Some(g0) => { let d0 = lifetime_domain(); let OneBacking { allocation, raw } = g0; let al0 = allocation; let v0 = into_slot<Pair>(raw); let p0 = loan_read(d0) { |s| initialize(v0, Pair { a: u8(1), b: u8(101) }, s) };
let e0 = loan_exclusive_read(d0) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
deallocate(al0, f0); finalize_domain(d0); unit }, };
match try_allocate_one<Pair>() { None => { unit }, Some(g1) => { let d1 = lifetime_domain(); let OneBacking { allocation, raw } = g1; let al1 = allocation; let v1 = into_slot<Pair>(raw); let p1 = loan_read(d1) { |s| initialize(v1, Pair { a: u8(1), b: u8(101) }, s) };
let e1 = loan_exclusive_read(d1) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
finalize_domain(d1); unit }, };
match try_allocate_one<Pair>() { None => { unit }, Some(g2) => { let d2 = lifetime_domain(); let OneBacking { allocation, raw } = g2; let al2 = allocation; let v2 = into_slot<Pair>(raw); let p2 = loan_read(d2) { |s| initialize(v2, Pair { a: u8(1), b: u8(101) }, s) };
let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Pair>(e2); deallocate(al2, f2);
finalize_domain(d2); unit }, };
unit }
