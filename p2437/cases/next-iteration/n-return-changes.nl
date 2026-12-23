fn z(p: ref<write, u8>, k: usize) -> unit { loop (i = usize(0)) { if (i < k) { store(p, u8(0)); return unit; } else { break unit; } }; unit }
fn main() -> unit { let d = u8(1); loan_write(d) { |s| z(s, usize(2)) }; let q = u8(9) / d; unit }
