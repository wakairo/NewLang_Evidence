sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K3) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, u8(2), s) }; match s { A3 => { let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, f); u8(1) }, B3 => { let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); deallocate(allocation, f); u8(2) }, C3 => { let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, f); u8(3) }, } }, } }
fn main() -> unit {
   run(true, false, K3::A3);
   run(false, true, K3::B3);
   run(false, false, K3::C3);
  unit
}
