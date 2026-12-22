fn run(w: ref<write,u8>) -> unit { let r = loop (i = u8(0), s = u8(0)) { if (i < u8(5)) { continue(i + u8(1), i); } else { break s; } }; store(w, r) }
fn main() -> unit { let a = u8(0); let u = loan_write(a) { |w| run(w) }; assert(a == u8(4)); unit }
