fn z(p: ref<write, u8>, k: usize) -> unit { loop (i = usize(0)) { if (i < k) { store(p, u8(0)); if (i == usize(1)) { return unit; } else { unit }; store(p, u8(4)); continue(i + usize(1)); } else { break unit; } }; unit }
fn main() -> unit { let d = u8(1); loan_write(d) { |s| z(s, usize(2)) }; let q = u8(9) / d; unit }
