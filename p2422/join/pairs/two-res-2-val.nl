sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let h = u8(1); let y = match s { A => { let a2 = allocation; deallocate(a2, raw); u8(1) }, B => { let r2 = raw; deallocate(allocation, r2); u8(2) }, }; assert(h == u8(1)); y }, } }
fn main() -> unit {
   let a0 = run(true, false, K::A); assert(a0 == u8(1));
   let a1 = run(false, true, K::B); assert(a1 == u8(2));
  unit
}
