fn read_it(r: ref<read,u32>) -> u32 { read(r) }
fn main() -> unit { let x = u32(7); let p = loan_read(x) { |r| ptr_from_ref(r) }; let v = loan_read_ptr(p) { |r| read_it(r) }; assert(v == u32(7)); unit }
