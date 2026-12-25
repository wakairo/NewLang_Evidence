fn find(s: span<read,u8>, x: u8) -> usize { loop (i = usize(0)) { if (i < len(s)) { let v = read(element(s, i)); if (v == x) { return i; } else { unit }; continue(i + usize(1)); } else { return i; } } }
fn main() -> unit { let a = Array<u8,2>{u8(1), u8(2)}; let r = loan_read(a) { |x| find(array_span(x), u8(2)) }; assert(r == usize(1)); unit }
