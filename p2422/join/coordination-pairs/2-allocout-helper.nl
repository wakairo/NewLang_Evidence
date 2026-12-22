fn mk(w: ref<write,u8>) -> unit { match try_allocate_one<u8>() { None => { let o = replace(w, u8(1)); unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); let o = replace(w, u8(2)); unit }, } }
fn go() -> u8 { let x = u8(7); loan_write(x) { |w| mk(w) }; x }
fn main() -> unit { let a = go(); assert(a == u8(2)); unit }
