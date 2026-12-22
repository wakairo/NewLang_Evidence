sum K { A, B }
sum K3 { A3, B3, C3 }
struct P { v: u8, n: u8 }
fn run(w: ref<write,P>, c: bool, s: K) -> u8 { match s { A => { let o = replace(w, P { v: u8(5), n: u8(6) }); unit }, B => { unit }, }; let q = read(w); q@v }
fn main() -> unit { let x = P { v: u8(7), n: u8(9) }; let a = loan_write(x) { |w| run(w, true, K::A) }; assert(a == u8(5)); assert(x@n == u8(6)); unit }
