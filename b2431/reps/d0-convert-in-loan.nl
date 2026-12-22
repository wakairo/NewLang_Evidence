fn small(x: usize) -> u8 { let z = u8(1); loan_read(z) { |r| if (x < usize(256)) { u8(x) } else { u8(0) } } }
fn main() -> unit { let v = small(usize(255)); assert(v == u8(255)); unit }
