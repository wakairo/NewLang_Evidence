fn g(v: ref<read,u8>, b: ref<write,Array<Option<u8>,2>>, i: usize) -> u8 {
    if (i >= usize(2)) { return u8(0); } else { unit };
    let x = read(v); store(element(array_span(b), i), Option<u8>::None); let y = read(v); y - x
}
fn f(b: ref<write,Array<Option<u8>,2>>, i: usize) -> u8 {
    if (i >= usize(2)) { return u8(0); } else { unit };
    loan_read_none(b, i)
}
fn loan_read_none(b: ref<write,Array<Option<u8>,2>>, i: usize) -> u8 { u8(0) }
fn h(a: ref<read,Array<Option<u8>,2>>, b: ref<write,Array<Option<u8>,2>>, i: usize) -> u8 {
    if (i >= usize(2)) { return u8(0); } else { unit };
    match element(array_span(a), i) { Some(v) => { g(v, b, i) }, None => { u8(0) } }
}
fn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::Some(u8(4)), Option<u8>::Some(u8(5))}; let r = loan_write(a) { |w| h(w, w, usize(1)) }; }
