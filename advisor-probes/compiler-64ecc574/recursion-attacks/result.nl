fn f(s: span<read,u8>, i: usize) -> usize { if (i < len(s)) { let j = f(s, i + usize(1)); let v = read(element(s, j)); usize(v) } else { i } }
fn main() -> unit { unit }
