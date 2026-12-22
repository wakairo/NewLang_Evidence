fn put(p: ref<write,u8>, v: u8) -> unit { store(p, v) }
fn run(w: ref<write,u8>) -> unit { loop (i = u8(0)) { if (i < u8(5)) { put(w, i); continue(i + u8(1)); } else { break unit; } } }
fn main() -> unit { let a = u8(0); let u = loan_write(a) { |w| run(w) }; unit }
