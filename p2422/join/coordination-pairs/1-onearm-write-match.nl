sum K { A, B }
sum K3 { A3, B3, C3 }
fn run(w: ref<write,u8>, c: bool, s: K) -> u8 { match s { A => { let o = replace(w, u8(5)); unit }, B => { unit }, }; read(w) }
fn main() -> unit { let x = u8(7); let y = u8(8); let a = loan_write(x) { |w| run(w, true, K::A) }; let b = loan_write(y) { |w| run(w, false, K::B) }; assert(a == u8(5)); assert(b == u8(8)); assert(x == u8(5)); assert(y == u8(8)); unit }
