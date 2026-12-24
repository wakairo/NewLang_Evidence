struct S { n: usize, a: Array<u8,4> }
fn main() -> unit {
    let v = S { n: usize(1), a: Array<u8,4>{u8(1), u8(2), u8(3), u8(4)} };
    let x = loan_read(v) { |r| let s = array_span(r@a); read(element(s, usize(0))) };
    assert(x == u8(1));
    unit
}
