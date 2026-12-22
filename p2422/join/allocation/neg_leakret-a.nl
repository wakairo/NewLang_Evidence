struct P { v: u8, n: u8 }
sum L { E, F(u8) }
sum K { A, B }
fn run(w: ref<write,u8>) -> u8 { let y = match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; store(w, u8(2)); return u8(4); }, }; y }
fn main() -> unit { let x = u8(1); let a = loan_write(x) { |w| run(w) }; unit }
