fn look(slot: ref<write,Option<u8>>) -> unit { let old = read(slot); unit }
fn main() -> unit {
    let slot = Option<u8>::Some(u8(3));
    loan_write(slot) { |w|
        match w {
            None => { unit },
            Some(v) => { look(w); store(v, u8(9)); unit },
        }
    };
    unit
}
