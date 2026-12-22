struct P { x: u8, y: u8 }
fn mk(a: u8) -> P { P { x: a, y: u8(2) } }
fn up(p: ref<write,P>, c: bool) -> bool { if (c) { let o = replace(p, mk(u8(9))); true } else { false } }
fn main() -> unit { let v = mk(u8(1)); let r = loan_write(v) { |w| up(w, true) }; assert(r); assert(v@x == u8(9)); unit }
