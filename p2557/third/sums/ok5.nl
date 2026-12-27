sum T { A, B(u32), C(Option<u8>), }
struct P { x: u32, y: u32 }
sum Shape { Dot(P), Line(u32), }
fn nested(a: Array<T,3>, i: usize) -> u32 {
    if (i >= usize(3)) { return u32(9); } else { unit };
    loan_read(a) { |r| match element(array_span(r), i) {
        A => { u32(0) }, B(n) => { read(n) },
        C(o) => { match o { Some(v) => { u32(read(v)) }, None => { u32(7) } } } } }
}
fn find(a: Array<Shape,3>, n: u32) -> u32 {
    loan_read(a) { |r| let s = array_span(r);
        let k = loop (i = usize(0)) {
            if (i >= len(s)) { break usize(99); } else { unit };
            match element(s, i) {
                Dot(p) => { let q = read(p); if (q@x == n) { break i; } else { continue(i + usize(1)); } },
                Line(l) => { let w = read(l); if (w == n) { break i; } else { continue(i + usize(1)); } }
            }
        };
        if (k < usize(3)) { u32(1) } else { u32(0) } }
}
fn early(a: Array<Shape,3>, i: usize) -> u32 {
    if (i >= usize(3)) { return u32(9); } else { unit };
    let v = loan_read(a) { |r| let s = array_span(r); match element(s, i) { Dot(p) => { let q = read(p); q@y }, Line(l) => { u32(0) } } };
    v
}
fn main() -> unit {
    let a = Array<T,3>{T::A, T::B(u32(5)), T::C(Option<u8>::Some(u8(3)))};
    let x = nested(a, usize(1)); assert(x == u32(5));
    let y = nested(a, usize(2)); assert(y == u32(3));
    let b = Array<Shape,3>{Shape::Dot(P{x: u32(1), y: u32(2)}), Shape::Line(u32(8)), Shape::Line(u32(9))};
    let z = find(b, u32(9)); assert(z == u32(1));
    let w = find(b, u32(7)); assert(w == u32(0));
    let e = early(b, usize(0)); assert(e == u32(2));
}
