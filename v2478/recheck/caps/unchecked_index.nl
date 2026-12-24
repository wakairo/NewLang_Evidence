fn at(a: Array<u8,4>, i: usize) -> u8 { loan_read(a) { |r| let s = array_span(r); assert(i < usize(4)); read(element(s, i)) } }
fn main() -> unit { let x = at(Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}, usize(1)); assert(x == u8(2)); unit }
