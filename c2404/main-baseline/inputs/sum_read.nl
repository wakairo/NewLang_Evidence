sum Sh { A(u8), B }
fn peek(r: ref<read,Sh>) -> u8 { match read(r) { A(v) => { v }, B => { u8(0) }, } }
fn main() -> unit { let x = Sh::A(u8(5)); let y = loan_read(x) { |r| peek(r) }; assert(y == u8(5)); unit }
