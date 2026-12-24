fn apply(x: m32, f: block(m32) -> m32) -> m32 { f(x) }
fn main() -> unit { let y = apply(m32(1)) { |v| v + m32(1) }; assert(y == m32(2)); unit }
