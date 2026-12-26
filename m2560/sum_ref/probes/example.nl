fn take_down(slot: ref<write,Option<u8>>) -> u8 {
    match slot {
        None => { u8(0) },
        Some(v) => {
            let old = read(v);
            store(v, u8(9));
            old
        },
    }
}

fn main() -> unit {
    let slot = Option<u8>::Some(u8(3));
    let old = loan_write(slot) { |w| take_down(w) };
    assert(old == u8(3))
}
