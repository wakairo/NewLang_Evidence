fn first(r: ref<read,Array<u8,4>>) -> u8 { let s = array_span(r); read(element(s, usize(0))) }
fn main() -> unit {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    let x = loan_read(a) { |r| first(r) };
    assert(x == u8(1));
    unit
}
