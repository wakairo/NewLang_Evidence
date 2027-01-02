fn read_it(p: ptr<u32>) -> u32 { let y = u32(3); let q = loan_read(y) { |r| ptr_from_ref(r) }; loan_read_ptr(q) { |r| read(r) } }
fn main() -> unit { let x = u32(7); let p = loan_read(x) { |r| ptr_from_ref(r) }; let v = read_it(p); assert(v == u32(3)); unit }
