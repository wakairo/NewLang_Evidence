fn f(s: span<write,usize>, t: span<read,usize>, d: u32) -> usize { if (d > u32(0) && len(s) > usize(0) && len(t) > usize(0)) { let a = read(element(t, usize(0))); if (a < len(t)) { let r = f(s, t, d - u32(1)); let b = read(element(t, usize(0))); read(element(t, b)) } else { usize(0) } } else { usize(0) } }
fn main() -> unit { unit }
