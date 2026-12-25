fn f(a: ref<read,Array<bool,256>>, p: ref<write,u8>) -> unit { unit }
fn main() -> unit { let p = u8(0); let t = Array<bool,2>{false,false}; loan_read(t) { |a| loan_write(p) { |x| store(x,u8(1)); unit } }; unit }
