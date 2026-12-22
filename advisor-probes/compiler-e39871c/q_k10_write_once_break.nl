fn run(w: ref<write,u8>) -> unit { loop (i = u8(0)) { if (i < u8(5)) { continue(i + u8(1)); } else { store(w, i); break unit; } } }
fn main() -> unit { let a = u8(0); let u = loan_write(a) { |w| run(w) }; assert(a == u8(5)); unit }
