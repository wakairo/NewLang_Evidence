fn put(r: ref<write,Array<u8,4>>) -> unit { let s = array_span(r); store(element(s, usize(0)), u8(9)) }
fn main() -> unit {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    loan_write(a) { |r| put(r) };
    let x = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(x == u8(9));
    unit
}
