// 32 the two spans in the wrong order
fn use(name: span<read,u8>, value: span<read,u8>) -> usize { len(name) }
fn f(a: span<read,u8>, b: span<read,u8>) -> usize { use(b, a) }
fn main() -> unit { unit }
