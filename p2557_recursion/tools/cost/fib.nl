fn fib(n: m32) -> m32 { if (n == m32(0)) { return m32(0); } else { unit }; if (n == m32(1)) { return m32(1); } else { unit }; let a = fib(n - m32(1)); let b = fib(n - m32(2)); a + b }
fn main() -> unit { let r = fib(m32(40)); assert(r == m32(102334155)); unit }
