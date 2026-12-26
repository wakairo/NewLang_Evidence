extern(c) type Handle;
unchecked extern(c) fn handle_add(h: ref<write,Handle>, v: u8) -> u32;
fn deeper(h: ref<write,Handle>, v: u8) -> u32 {
    handle_add(h, v)
}
fn relay(h: ref<write,Handle>, v: u8) -> u32 {
    if (v == u8(0)) { u32(0) } else { deeper(h, v) }
}
export(c) fn feed(nonnull h: ref<write,Handle>, x: u8) -> u32 {
    let a = relay(h, x);
    let b = relay(h, u8(0));
    let c = relay(h, x);
    if (b == u32(0)) { c } else { a }
}
