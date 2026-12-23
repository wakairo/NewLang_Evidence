fn z(r: ref<write,u8>) -> unit { store(r, u8(0)); unit }
fn h(r: ref<write,u8>) -> unit { z(r); unit }
fn f(n: usize) -> u8 { let d = u8(1); loop (i = usize(0)) { if (i < n) { let t = u8(9) / d; loan_write(d) { |r| h(r) }; continue(i + usize(1)); } else { break unit; } }; d }
fn main() -> unit { unit }
