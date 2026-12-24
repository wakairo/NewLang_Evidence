fn inc(x: m32) -> m32 { x + m32(1) }
struct Ops { run: fn(m32) -> m32 }
fn main() -> unit { let o = Ops { run: inc }; let r = o@run; let y = r(m32(1)); assert(y == m32(2)); unit }
