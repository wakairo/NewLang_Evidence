struct Pair { a: u8, b: u8 }
fn main() -> unit {
let done = loop(i = usize(0)) { if (i < usize(3)) {
match try_allocate_one<Pair>() { None => { unit }, Some(g0) => { let d0 = lifetime_domain(); let OneBacking { allocation, raw } = g0; let al0 = allocation; let v0 = into_slot<Pair>(raw); let p0 = loan_read(d0) { |s| initialize(v0, Pair { a: u8(1), b: u8(101) }, s) };
let e0 = loan_exclusive_read(d0) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
let rr = loan_read(d0) { |s| let r = ref_from_ptr(read, p0, s); read(r) }; finalize_domain(d0); unit }, };
continue(i + usize(1)); } else { break i; } };
unit }
