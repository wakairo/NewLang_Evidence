sum Msg { Num(u8), Empty, }
fn f(m: ref<read,Msg>) -> u8 { match m { Num(p) => { match try_allocate_one<u8>() { None => { return u8(0); }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); read(p) }, } }, Empty => { u8(9) }, } }
fn main() -> unit { let a = Msg::Num(u8(1)); let z = loan_read(a) { |r| f(r) }; assert(z == u8(1)); unit }
