fn f(a: usize, b: usize) -> u8 { assert(b <= a); let k = a - b; if (k > a) { u8(99) } else { u8(1) } }
fn main() -> unit { let r = f(usize(2), usize(5)); assert(r != u8(99)) }
