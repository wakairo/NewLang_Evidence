fn f(a: ref<read,Array<u8,8>>, n: usize) -> u8 { if (n <= usize(8)) { let q = subspan(array_span(a), usize(0), n); if (usize(0) < len(q)) { read(element(q, usize(0))) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { let t = Array<u8,8>{u8(1), u8(2), u8(3), u8(0), u8(0), u8(0), u8(0), u8(0)}; let r = loan_read(t) { |p| f(p, usize(3)) }; assert(r == u8(1)); unit }
