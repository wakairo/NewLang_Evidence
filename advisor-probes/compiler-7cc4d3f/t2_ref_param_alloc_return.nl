fn f(w: ref<read,u8>) -> u8 { match try_allocate_one<u8>() { None => { return u8(0); }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); read(w) }, } }
fn main() -> unit { let a = u8(1); let z = loan_read(a) { |r| f(r) }; unit }
