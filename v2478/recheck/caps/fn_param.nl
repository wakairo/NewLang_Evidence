fn inc(x: m32) -> m32 { x + m32(1) }
fn apply(f: fn(m32) -> m32, x: m32) -> m32 { f(x) }
fn main() -> unit { let y = apply(inc, m32(1)); assert(y == m32(2)); unit }
