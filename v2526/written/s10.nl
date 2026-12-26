fn incomplete(z: span<read,u8>) -> i32 { if (len(z) == usize(0)) { i32(1) } else { i32(0) } }
fn complete(z: span<read,u8>) -> i32 { let r = incomplete(z); if (r == i32(0)) { i32(1) } else { i32(0) } }
fn main() -> unit { let a = Array<u8,1>{u8(59)}; let r = loan_read(a) { |x| complete(array_span(x)) }; assert(r == i32(1)); unit }
