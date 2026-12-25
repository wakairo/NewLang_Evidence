struct Part { off: usize, n: usize }
fn part(l: usize, o: usize) -> Part { if (l <= o) { Part { off: o, n: l - o } } else { Part { off: usize(0), n: usize(0) } } }
fn f(s: span<read,u8>, o: usize) -> u8 { let Part { off, n } = part(len(s), o); let q = subspan(s, off, n); if (usize(0) < len(q)) { read(element(q, usize(0))) } else { u8(0) } }
fn main() -> unit { let a = Array<u8,5>{u8(3), u8(1), u8(4), u8(1), u8(5)}; let x = loan_read(a) { |r| f(array_span(r), usize(4)) }; assert(x == u8(5));  unit }
