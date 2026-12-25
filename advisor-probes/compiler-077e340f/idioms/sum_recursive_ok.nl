fn f(s: span<read,u8>) -> u32 { if (len(s) == usize(0)) { return u32(0); } else { unit }; let h = u32(read(element(s, usize(0)))); let t = f(subspan(s, usize(1), len(s) - usize(1))); if (t < u32(1000000)) { h + t } else { t } }
fn main() -> unit { let a = Array<u8,5>{u8(3), u8(1), u8(4), u8(1), u8(5)}; let x = loan_read(a) { |r| f(array_span(r)) }; assert(x == u32(14));  unit }
