fn bump(a: Array<Option<u8>,3>, i: usize) -> Array<Option<u8>,3> {
    if (i >= usize(3)) { return a; } else { unit };
    loan_write(a) { |w|
        let e = element(array_span(w), i);
        match e { Some(v) => { store(v, u8(9)); }, None => { unit } }
    };
    a
}
fn main() -> unit { let a = Array<Option<u8>,3>{Option<u8>::None, Option<u8>::Some(u8(4)), Option<u8>::None}; let b = bump(a, usize(1)); let x = loan_read(b) { |r| let o = read(element(array_span(r), usize(1))); match o { Some(v) => { v }, None => { u8(0) } } }; assert(x == u8(9)); }
