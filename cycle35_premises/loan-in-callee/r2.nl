fn read_it(p: ptr<u32>) -> u32 { loan_read_ptr(p) { |r| read(r) } }
fn main() -> unit { let x = u32(7); let p = loan_read(x) { |r| ptr_from_ref(r) }; let v = read_it(p); assert(v == u32(7)); unit }
