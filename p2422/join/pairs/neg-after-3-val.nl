sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K3) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let y = match s { A3 => { deallocate(allocation, raw); u8(1) }, B3 => { deallocate(allocation, raw); u8(2) }, C3 => { deallocate(allocation, raw); u8(3) }, }; deallocate(allocation, raw); y }, } }
fn main() -> unit {
   run(true, false, K3::A3);
   run(false, true, K3::B3);
   run(false, false, K3::C3);
  unit
}
