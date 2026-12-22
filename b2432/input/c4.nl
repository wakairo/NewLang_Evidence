struct Pair { a: u8, b: u8 }

fn main() -> unit {
match try_allocate_one<Pair>() { None => { unit }, Some(g0) => {
let life = lifetime_domain();
let OneBacking { allocation, raw } = g0; let al0 = allocation; let v0 = into_slot<Pair>(raw);
let p0 = loan_read(life) { |s| initialize(v0, Pair { a: u8(1), b: u8(101) }, s) };
match try_allocate_one<Pair>() { None => { let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, Some(g1) => {
let OneBacking { allocation, raw } = g1; let al1 = allocation; let v1 = into_slot<Pair>(raw);
let p1 = loan_read(life) { |s| initialize(v1, Pair { a: u8(2), b: u8(102) }, s) };
match try_allocate_one<Pair>() { None => { let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, Some(g2) => {
let OneBacking { allocation, raw } = g2; let al2 = allocation; let v2 = into_slot<Pair>(raw);
let p2 = loan_read(life) { |s| initialize(v2, Pair { a: u8(3), b: u8(103) }, s) };
match try_allocate_one<Pair>() { None => { let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Pair>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Pair>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Pair { a: u8(4), b: u8(104) }, s) };

let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Pair>(e3); deallocate(al3, f3);
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Pair>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, } }, } }, } }, }
}
