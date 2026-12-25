fn f(s: span<read,u8>) -> u8 { if (len(s) == usize(0)) { return u8(3); } else { unit }; loop (i = usize(0), m = usize(0)) { if (i < len(s)) { let v = read(element(s, m)); continue(i + usize(1), i + usize(1)); } else { return u8(3); } } }
fn main() -> unit { let a = Array<u8,5>{u8(3), u8(1), u8(4), u8(1), u8(5)}; let x = loan_read(a) { |r| f(array_span(r)) }; assert(x == u8(3)); unit }
