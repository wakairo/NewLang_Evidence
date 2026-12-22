fn run(w: ref<write,bool>) -> unit { unit }
fn main() -> unit { let a = u8(0); let u = loan_write(a) { |w| loop (i = u8(0)) { if (i < u8(5)) { store(w, u8(1)); continue(i + u8(1)); } else { break unit; } } }; unit }
