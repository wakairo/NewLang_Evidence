fn main() -> unit { let v = u8(7); let z = loan_read(v) { |r| loop (i = usize(0), q = r) { if (i < usize(3)) { continue(i + usize(1), q); } else { break read(q); } } }; assert(z == u8(7)); unit }
