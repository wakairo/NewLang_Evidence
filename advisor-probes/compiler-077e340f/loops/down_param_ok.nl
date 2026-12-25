fn f(s: span<read,u8>, n: usize) -> u8 { if (n > len(s)) { return u8(3); } else { unit }; loop (i = n) { if (i > usize(0)) { let v = read(element(s, i - usize(1))); continue(i - usize(1)); } else { return u8(3); } } }
fn main() -> unit { let a = Array<u8,5>{u8(3), u8(1), u8(4), u8(1), u8(5)}; let x = loan_read(a) { |r| f(array_span(r), usize(5)) }; assert(x == u8(3)); unit }
