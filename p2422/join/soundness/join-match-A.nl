sum K { A, B }
struct P { v: u8, n: u8 }
sum L { E, F(u8) }
fn f(w: ref<write,u8>, c: bool, s: K) -> unit { match s { A => { unit }, B => { store(w, u8(5)); unit }, } }
fn main() -> unit { let x = u8(200); loan_write(x) { |w| f(w, true, K::A) }; let y = x + u8(60); unit }
