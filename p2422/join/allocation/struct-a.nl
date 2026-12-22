struct P { v: u8, n: u8 }
sum L { E, F(u8) }
sum K { A, B }
fn run(w: ref<write,P>) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); store(w, P { v: u8(5), n: u8(6) }); u8(4) }, } }
fn main() -> unit { let x = P { v: u8(1), n: u8(2) }; let a = loan_write(x) { |w| run(w) }; assert(a == u8(4)); let q = x@n; assert(q == u8(6)); unit }
