sum K { A, B }
struct P { v: u8, n: u8 }
sum L { E, F(u8) }
fn f(w: ref<write,u8>, c: bool, s: K) -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); match s { A => { return unit; }, B => { unit }, } }, }; store(w, u8(5)); unit }
fn main() -> unit { let x = u8(200); loan_write(x) { |w| f(w, true, K::B) }; let y = x + u8(60); unit }
