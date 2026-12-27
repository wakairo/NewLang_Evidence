sum S { Dot(u8), Line(u32), }
fn two(a: Array<S,3>, i: usize) -> u32 {
    if (i >= usize(3)) { return u32(9); } else { unit };
    loan_read(a) { |r| let e = element(array_span(r), i);
        let x = match e { Dot(p) => { u32(1) }, Line(l) => { read(l) } };
        let y = match e { Dot(p) => { u32(2) }, Line(l) => { read(l) } };
        let z = read(e);
        let w = match z { Dot(p) => { u32(4) }, Line(l) => { l } };
        assert(x <= u32(8)); if (y == x) { w } else { u32(77) } }
}
fn main() -> unit {
    let a = Array<S,3>{S::Dot(u8(1)), S::Line(u32(8)), S::Dot(u8(3))};
    let x = two(a, usize(0)); assert(x == u32(77));
    let y = two(a, usize(1)); assert(y == u32(8));
}
