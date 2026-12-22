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
match try_allocate_one<Pair>() { None => { let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Pair>(e3); deallocate(al3, f3);
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Pair>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Pair>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Pair { a: u8(5), b: u8(105) }, s) };
match try_allocate_one<Pair>() { None => { let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Pair>(e4); deallocate(al4, f4);
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Pair>(e3); deallocate(al3, f3);
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Pair>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Pair>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Pair { a: u8(6), b: u8(106) }, s) };
match try_allocate_one<Pair>() { None => { let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Pair>(e5); deallocate(al5, f5);
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Pair>(e4); deallocate(al4, f4);
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Pair>(e3); deallocate(al3, f3);
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Pair>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Pair>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Pair { a: u8(7), b: u8(107) }, s) };
match try_allocate_one<Pair>() { None => { let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Pair>(e6); deallocate(al6, f6);
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Pair>(e5); deallocate(al5, f5);
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Pair>(e4); deallocate(al4, f4);
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Pair>(e3); deallocate(al3, f3);
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Pair>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Pair>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Pair { a: u8(8), b: u8(108) }, s) };

let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Pair>(e7); deallocate(al7, f7);
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Pair>(e6); deallocate(al6, f6);
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Pair>(e5); deallocate(al5, f5);
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Pair>(e4); deallocate(al4, f4);
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Pair>(e3); deallocate(al3, f3);
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Pair>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Pair>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, } }, } }, } }, } }, } }, } }, } }, }
}
