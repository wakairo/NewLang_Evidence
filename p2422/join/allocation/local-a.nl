struct P { v: u8, n: u8 }
sum L { E, F(u8) }
sum K { A, B }
fn run(w: ref<write,u8>) -> u8 { let q = u8(3); match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); loan_write(q) { |t| store(t, u8(8)) }; unit }, }; q }
fn main() -> unit { let x = u8(1); let a = loan_write(x) { |w| run(w) }; assert(a == u8(8)); let q = x; assert(q == u8(1)); unit }
