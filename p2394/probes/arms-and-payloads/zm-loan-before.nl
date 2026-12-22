fn main() -> unit { let c = u8(7); let d = loan_read(c) { |r| read(r) }; assert(d == u8(7));
 match try_allocate_one<u8>() { None => { unit }, Some(s) => { let OneBacking { allocation, raw } = s; deallocate(allocation, raw); unit }, } }
