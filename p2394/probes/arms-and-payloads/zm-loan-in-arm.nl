fn main() -> unit { let c = u8(7);
 match try_allocate_one<u8>() { None => { let d = loan_write(c) { |r| replace(r, u8(8)) }; assert(d == u8(7)); unit }, Some(s) => { let OneBacking { allocation, raw } = s; deallocate(allocation, raw); let d = loan_write(c) { |r| replace(r, u8(8)) }; assert(d == u8(7)); unit }, } }
