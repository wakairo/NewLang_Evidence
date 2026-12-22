sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K3) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, u8(2), s) }; match s { A3 => { loan_read(life) { |s| store(ref_from_ptr(write, p, s), u8(7)) }; unit }, B3 => { loan_read(life) { |s| store(ref_from_ptr(write, p, s), u8(8)) }; unit }, C3 => { loan_read(life) { |s| store(ref_from_ptr(write, p, s), u8(9)) }; unit }, }; let seen = loan_read(life) { |s| read(ref_from_ptr(read, p, s)) }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, f); seen }, } }
fn main() -> unit {
   let a0 = run(true, false, K3::A3); assert(a0 == u8(7));
   let a1 = run(false, true, K3::B3); assert(a1 == u8(8));
   let a2 = run(false, false, K3::C3); assert(a2 == u8(9));
  unit
}
