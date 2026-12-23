fn inc(r: ref<write,u8>) -> unit { let x = read(r); if (x < u8(255)) { store(r, x + u8(1)); unit } else { unit } }
fn f(n: usize) -> u8 { let c = u8(0); loop (i = usize(0)) { if (i < n) { loan_write(c) { |r| inc(r) }; continue(i + usize(1)); } else { break unit; } }; c }
fn main() -> unit { let z = f(usize(4)); assert(z == u8(4)); unit }
