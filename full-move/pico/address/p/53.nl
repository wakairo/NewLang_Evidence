// 53 ptr as a parameter, lent again
fn f(p: ptr<u8>) -> u8 { loan_read_ptr(p) { |r| read(r) } }
fn main() -> unit { unit }
