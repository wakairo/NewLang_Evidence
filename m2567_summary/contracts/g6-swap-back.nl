fn twice(a: ref<write,Option<u8>>, b: ref<write,Option<u8>>) -> unit { swap(a, b); swap(a, b); unit }
fn main() -> unit {
    let slot = Option<u8>::Some(u8(3)); let other = Option<u8>::None;
    loan_write(slot) { |w| loan_write(other) { |x|
        match w {
            None => { unit },
            Some(v) => { twice(w, x); store(v, u8(9)); unit },
        }
    } };
    unit
}
