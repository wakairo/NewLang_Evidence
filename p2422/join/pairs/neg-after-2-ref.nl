sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, r: ref<read,K>) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let y = match r { A => { deallocate(allocation, raw); u8(1) }, B => { deallocate(allocation, raw); u8(2) }, }; deallocate(allocation, raw); y }, } }
fn main() -> unit {
   let s0 = K::A; loan_read(s0) { |r| run(true, false, r) };
   let s1 = K::B; loan_read(s1) { |r| run(false, true, r) };
  unit
}
