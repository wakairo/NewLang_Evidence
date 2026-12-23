struct T { a: u8, b: usize }
fn main() -> unit { let x = T { a: u8(1), b: usize(2) }; let y = T { a: u8(3), b: usize(4) }; loan_write(x) { |r| loan_write(y) { |s| swap(r, s) } }; let k = x@a; assert(k == u8(3)); unit }
