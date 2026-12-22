struct Pair { a: u8, b: u8 }
fn main() -> unit {
match try_allocate_one<Pair>() { None => { unit }, Some(g0) => { let d0 = lifetime_domain(); let OneBacking { allocation, raw } = g0; let al0 = allocation; let v0 = into_slot<Pair>(raw); let p0 = loan_read(d0) { |s| initialize(v0, Pair { a: u8(1), b: u8(101) }, s) };
match try_allocate_one<Pair>() { None => { let e0 = loan_exclusive_read(d0) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(d0); unit }, Some(g1) => { let d1 = lifetime_domain(); let OneBacking { allocation, raw } = g1; let al1 = allocation; let v1 = into_slot<Pair>(raw); let p1 = loan_read(d1) { |s| initialize(v1, Pair { a: u8(1), b: u8(101) }, s) };
let e0 = loan_exclusive_read(d0) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(d0);
let e1 = loan_exclusive_read(d1) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
finalize_domain(d1); unit }, } }, }
}
