sum S { A, B(u8) }
fn f(x: u8, k: usize) -> u8 { let s = S::A; loop (i = usize(0)) { if (i < k) { loan_write(s) { |r| store(r, S::B(x)) }; continue(i + usize(1)); } else { break unit; } }; match s { A => { u8(1) }, B(v) => { v }, } }
fn main() -> unit { let r0 = f(u8(7), usize(0)); assert(r0 == u8(1)); let r1 = f(u8(7), usize(1)); assert(r1 == u8(7)); let r2 = f(u8(7), usize(3)); assert(r2 == u8(7)); unit }
