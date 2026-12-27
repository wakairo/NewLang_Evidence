// 64 local product that holds a ref
struct R { r: ref<read,u8> }
fn f(b: ref<read,u8>) -> u8 { let x = R { r: b }; read(x@r) }
fn main() -> unit { unit }
