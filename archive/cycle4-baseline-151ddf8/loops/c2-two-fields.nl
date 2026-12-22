struct P { a: u8, b: u8 }
fn f(x: u8, k: usize) -> u8 { let p = P { a: u8(1), b: u8(2) }; loop (i = usize(0)) { if (i < k) { loan_write(p@a) { |r| store(r, x) }; loan_write(p@b) { |r| store(r, x) }; continue(i + usize(1)); } else { break unit; } }; p@a }
fn main() -> unit { let r0 = f(u8(7), usize(0)); assert(r0 == u8(1)); let r1 = f(u8(7), usize(1)); assert(r1 == u8(7)); let r2 = f(u8(7), usize(3)); assert(r2 == u8(7)); unit }
