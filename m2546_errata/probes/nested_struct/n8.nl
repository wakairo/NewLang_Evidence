struct S { t: u32, n: u8 }
fn h(t: ref<read,u32>) -> u32 { read(t) }
fn g(s: ref<read,S>) -> u32 { h(s@t) }
fn main() -> unit { unit }
