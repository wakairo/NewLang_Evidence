struct Inner { a: u32, b: u32 }
struct Outer { inner: Inner, c: u32 }
fn clear(d: ref<write,Inner>) -> unit { store(d@a, u32(0)) }
fn close(d: ref<write,Outer>) -> unit { clear(d@inner) }
fn main() -> unit { unit }
