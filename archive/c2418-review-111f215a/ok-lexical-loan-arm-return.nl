struct C { v: u8 }
fn t(w: ref<write,u8>) -> u8 { match try_allocate_one<C>() { None => { let o = replace(w, u8(2)); return u8(0); }, Some(g) => {
  let OneBacking { allocation, raw } = g; deallocate(allocation, raw); let o = replace(w, u8(3)); return o; } } }
fn main() -> unit { let n = u8(1); let x = loan_write(n) { |w| t(w) }; assert(x == u8(1)); assert(n == u8(3)); unit }
