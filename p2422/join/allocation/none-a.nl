struct P { v: u8, n: u8 }
sum L { E, F(u8) }
sum K { A, B }
fn run(w: ref<write,u8>) -> u8 { match try_allocate_one<u8>() { None => { store(w, u8(9)); u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(4) }, } }
fn main() -> unit { let x = u8(1); let a = loan_write(x) { |w| run(w) }; assert(a == u8(4)); let q = x; assert(q == u8(1)); unit }
