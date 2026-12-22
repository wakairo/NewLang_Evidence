fn h(w: ref<write,u8>) -> unit { loop (i = u8(0)) { if (i < u8(3)) { let o = replace(w, i); continue(i + u8(1)); } else { break unit; } } }
fn main() -> unit { let x = u8(9); loan_write(x) { |w| h(w) }; assert(x == u8(2)); unit }
