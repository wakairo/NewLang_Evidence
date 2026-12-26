fn f(s: span<read,u8>, i: usize) -> u8 { let n = len(s); if (i < n) { let r = n - i; if (r > usize(1)) { let e = i + r; let k = e - usize(1); read(element(s, k)) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }
