fn main() -> unit {
    let slot = Option<u8>::Some(u8(3));
    loan_write(slot) { |w|
        match w {
            None => { unit },
            Some(v) => { let old = read(w); store(w, Option<u8>::None); store(w, old); store(v, u8(9)); unit },
        }
    };
    unit
}
