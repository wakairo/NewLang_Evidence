struct Node { p: u8, q: u8 }

fn main() -> unit {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => {
let life = lifetime_domain();
let OneBacking { allocation, raw } = g0; let al0 = allocation; let v0 = into_slot<Node>(raw);
let p0 = loan_read(life) { |s| initialize(v0, Node { p: u8(1), q: u8(2) }, s) };
match try_allocate_one<Node>() { None => { let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, Some(g1) => {
let OneBacking { allocation, raw } = g1; let al1 = allocation; let v1 = into_slot<Node>(raw);
let p1 = loan_read(life) { |s| initialize(v1, Node { p: u8(1), q: u8(2) }, s) };
let x = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@q, u8(9)) }; let y = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@p, u8(3)) }; let z = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@p) }; assert(z == u8(3));
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, } }, }
}
