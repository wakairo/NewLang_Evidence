fn g(r: ref<write,u8>, x: u8, k: usize) -> unit { loop (i = usize(0)) { if (i < k) { store(r, x); continue(i + usize(1)); } else { break unit; } } }
fn f(x: u8, k: usize) -> u8 { let t = u8(1); loan_write(t) { |r| g(r, x, k) }; t }
fn main() -> unit { let r0 = f(u8(7), usize(0)); assert(r0 == u8(1)); let r1 = f(u8(7), usize(1)); assert(r1 == u8(7)); let r2 = f(u8(7), usize(3)); assert(r2 == u8(7)); unit }
