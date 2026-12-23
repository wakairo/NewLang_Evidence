fn z(p: ref<write, u8>, k: usize) -> u8 { loop (i = usize(0)) { if (i < k) { store(p, u8(0)); continue(i + usize(1)); } else { return u8(0); } } }
fn main() -> unit { let d = u8(1); let r = loan_write(d) { |s| z(s, usize(2)) }; let q = u8(9) / d; unit }
