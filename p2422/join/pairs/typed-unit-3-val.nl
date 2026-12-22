sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K3) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, u8(2), s) }; match s { A3 => { let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, f); unit }, B3 => { let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, f); unit }, C3 => { let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, f); unit }, }; u8(4) }, } }
fn main() -> unit {
   let a0 = run(true, false, K3::A3); assert(a0 == u8(4));
   let a1 = run(false, true, K3::B3); assert(a1 == u8(4));
   let a2 = run(false, false, K3::C3); assert(a2 == u8(4));
  unit
}
