fn put_back(slot: ref<write,Option<u8>>) -> unit {
    let old = read(slot);
    store(slot, Option<u8>::None); store(slot, Option<u8>::Some(u8(1)));

    unit
}
fn main() -> unit {
    let slot = Option<u8>::Some(u8(3));
    loan_write(slot) { |w|
        match w {
            None => { unit },
            Some(v) => { put_back(w); store(v, u8(9)); unit },
        }
    };
    unit
}
