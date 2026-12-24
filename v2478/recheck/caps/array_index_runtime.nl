fn at(i: usize) -> u8 {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    if (i < usize(4)) {
        loan_read(a) { |r| let s = array_span(r); read(element(s, i)) }
    } else { u8(0) }
}
fn main() -> unit { let x = at(usize(2)); assert(x == u8(3)); unit }
