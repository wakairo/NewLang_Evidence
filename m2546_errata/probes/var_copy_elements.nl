fn f(copy_elements: u8) -> u8 { copy_elements }
fn main() -> unit { let copy_elements = u8(3); let x = f(copy_elements); assert(x == u8(3)) }
