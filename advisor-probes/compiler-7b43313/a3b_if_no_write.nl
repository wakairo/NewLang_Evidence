fn tune(w: ref<write,u8>, k: u8) -> u8 {
    let r = if (k < u8(10)) { let o = replace(w, u8(1)); o } else { u8(99) };
    r
}
struct Box { v: u8, s: u8 }
fn main() -> unit {
    let x = Box { v: u8(7), s: u8(8) };
    let b = loan_write(x@v) { |w| tune(w, u8(25)) };
    assert(b == u8(99)); assert(x@v == u8(7));
    unit
}
