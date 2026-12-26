struct P { a: u32, b: u32 }
fn f(s: span<write,P>, i: usize) -> unit { if (i < len(s)) { let r = element(s, i); store(r.b, u32(1)); } else { unit } }
fn main() -> unit { unit }
