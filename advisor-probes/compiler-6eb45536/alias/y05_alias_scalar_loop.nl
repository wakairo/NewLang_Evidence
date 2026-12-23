fn g(p: ref<write,u8>, q: ref<write,u8>, n: usize) -> u8 { store(q, u8(4)); loop (i = usize(0)) { if (i < n) { store(p, u8(0)); continue(i + usize(1)); } else { break unit; } }; let d = read(q); u8(8) / d }
fn main() -> unit { let v = u8(1); let z = loan_write(v) { |r| g(r, r, usize(1)) }; unit }
