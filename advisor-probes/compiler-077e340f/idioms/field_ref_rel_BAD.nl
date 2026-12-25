struct Part { off: usize, n: usize }
fn f(s: span<read,u8>, p: ref<read,Part>) -> u8 { if (read(p@off) <= len(s)) { let left = len(s) - read(p@off); if (read(p@n) <= len(s)) { let q = subspan(s, read(p@off), read(p@n)); if (usize(0) < len(q)) { read(element(q, usize(0))) } else { u8(0) } } else { u8(0) } } else { u8(0) } }
fn main() -> unit { let a = Array<u8,5>{u8(3), u8(1), u8(4), u8(1), u8(5)}; let g = Part { off: usize(4), n: usize(1) }; let x = loan_read(a) { |r| loan_read(g) { |z| f(array_span(r), z) } }; assert(x == u8(5));  unit }
