fn f(n: usize) -> u8 { let t = u8(0); let s = State0 { a: u8(0), b: usize(0) }; loop (i = usize(0)) { if (i < n) { loan_write(s@b) { |r| store(r, i) }; continue(i + usize(1)); } else { break unit; } }; s@a }
struct State0 { a: u8, b: usize }
fn main() -> unit { let z = f(usize(2)); assert(z == u8(0)); unit }
