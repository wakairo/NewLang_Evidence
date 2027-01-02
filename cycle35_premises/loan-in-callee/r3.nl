fn main() -> unit { let x = u32(7); let p = loan_read(x) { |r| ptr_from_ref(r) }; let v = loan_read_ptr(p) { |r| read(r) }; assert(v == u32(7)); unit }
