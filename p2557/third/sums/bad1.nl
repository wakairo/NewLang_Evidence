sum S { Dot(u8), Line(u32), }
fn f(a: ref<read,Array<S,2>>, b: ref<write,Array<S,2>>) -> u8 {
    match element(array_span(a), usize(1)) {
        Dot(v) => { store(element(array_span(b), usize(1)), S::Line(u32(200))); read(v) },
        Line(l) => { u8(0) }
    }
}
fn main() -> unit { let a = Array<S,2>{S::Dot(u8(4)), S::Dot(u8(5))}; let r = loan_write(a) { |w| f(w, w) }; }
