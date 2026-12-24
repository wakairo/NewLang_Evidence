fn first(a: Array<u8,4>) -> u8 {
    loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) }
}
fn main() -> unit { let x = first(Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}); assert(x == u8(1)); unit }
