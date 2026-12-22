sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, r: ref<read,K3>) -> u8 { let q = Array<u8,3>{u8(1), u8(2), u8(3)}; match r { A3 => { loan_write(q) { |t| store(element(array_span(t), usize(1)), u8(5)) }; unit }, B3 => { unit }, C3 => { unit }, }; loan_read(q) { |t| read(element(array_span(t), usize(1))) } }
fn main() -> unit {
   let s0 = K3::A3; let a0 = loan_read(s0) { |r| run(true, false, r) }; assert(a0 == u8(5));
   let s1 = K3::B3; let a1 = loan_read(s1) { |r| run(false, true, r) }; assert(a1 == u8(2));
   let s2 = K3::C3; let a2 = loan_read(s2) { |r| run(false, false, r) }; assert(a2 == u8(2));
  unit
}
