fn f(a: ref<read,Array<Option<u8>,2>>, b: ref<write,Array<Option<u8>,2>>, i: usize) -> u8 {
    if (i >= usize(2)) { return u8(0); } else { unit };
    let r = loop (k = usize(0)) {
      match element(array_span(a), i) {
        Some(v) => { store(element(array_span(b), i), Option<u8>::None); if (k > usize(3)) { break read(v); } else { continue(k + usize(1)); } },
        None => { return u8(0); }
      }
    };
    r
}
fn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::Some(u8(4)), Option<u8>::Some(u8(5))}; let r = loan_write(a) { |w| f(w, w, usize(1)) }; }
