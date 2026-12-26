fn fill_bytes(s: span<write,u8>, x: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            store(element(s, i), x);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}
fn relay_call(s: span<write,u8>, x: u8) -> unit {
    fill_bytes(s, x)
}
