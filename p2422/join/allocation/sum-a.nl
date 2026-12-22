struct P { v: u8, n: u8 }
sum L { E, F(u8) }
sum K { A, B }
fn run(w: ref<write,L>) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); store(w, L::F(u8(5))); u8(4) }, } }
fn main() -> unit { let x = L::E; let a = loan_write(x) { |w| run(w) }; assert(a == u8(4)); let q = match x { E => { u8(0) }, F(v) => { v } }; assert(q == u8(5)); unit }
