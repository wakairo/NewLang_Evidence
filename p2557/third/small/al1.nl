fn f(a: ref<read,Array<Option<u8>,2>>, b: ref<write,Array<Option<u8>,2>>, i: usize) -> u8 {
    if (i >= usize(2)) { return u8(0); } else { unit };
    match element(array_span(a), i) {
        Some(v) => { let x = read(v); store(element(array_span(b), i), Option<u8>::Some(u8(200))); let y = read(v); if (x == y) { u8(1) } else { u8(2) } },
        None => { u8(0) }
    }
}
fn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::Some(u8(4)), Option<u8>::Some(u8(5))}; let r = loan_write(a) { |w| f(w, w, usize(1)) }; assert(r == u8(2)); }
