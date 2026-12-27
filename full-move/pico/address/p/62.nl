// 62 cut by a place that a function gave, no test
fn find(s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == x) { return i; } else { continue(i + usize(1)); } } else { return i; } }
}
fn use(s: span<read,u8>) -> usize { len(s) }
fn f(b: span<read,u8>) -> usize { let at = find(b, u8(58)); use(subspan(b, usize(0), at)) }
fn main() -> unit { unit }
