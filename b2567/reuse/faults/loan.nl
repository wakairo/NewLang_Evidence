fn put(e: ref<write,Option<u8>>, some: bool) -> unit { if (some) { store(e, Option<u8>::Some(u8(1))); unit } else { store(e, Option<u8>::None); unit } }
fn main() -> unit {
    let s = Option<u8>::Some(u8(3)); let o = Option<u8>::None;
    loan_write(o) { |w| put(w, true) };
    let t = loan_write(s) { |w| match w { None => { u8(0) }, Some(v) => { put(w, false); read(v) }, } };
    unit
}
