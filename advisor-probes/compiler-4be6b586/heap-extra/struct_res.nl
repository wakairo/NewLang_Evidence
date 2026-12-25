struct R { ok: bool, i: usize }
fn find(s: span<read,u8>, x: u8) -> R { loop (i = usize(0)) { if (i < len(s)) { let v = read(element(s, i)); if (v == x) { return R { ok: true, i: i }; } else { continue(i + usize(1)); } } else { return R { ok: false, i: i }; } } }
fn main() -> unit { let a = Array<u8,2>{u8(1), u8(2)}; let r = loan_read(a) { |x| find(array_span(x), u8(2)) }; let k = r@i; assert(k == usize(1)); unit }
