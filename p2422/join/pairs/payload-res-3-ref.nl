sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, r: ref<read,K3>) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let y = match r { A3 => { deallocate(allocation, raw); let t = match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g;deallocate(allocation, raw); u8(1) }, }; t }, B3 => { deallocate(allocation, raw); u8(2) }, C3 => { deallocate(allocation, raw); u8(3) }, }; y }, } }
fn main() -> unit {
   let s0 = K3::A3; let a0 = loan_read(s0) { |r| run(true, false, r) }; assert(a0 == u8(1));
   let s1 = K3::B3; let a1 = loan_read(s1) { |r| run(false, true, r) }; assert(a1 == u8(2));
   let s2 = K3::C3; let a2 = loan_read(s2) { |r| run(false, false, r) }; assert(a2 == u8(3));
  unit
}
