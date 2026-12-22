fn put(w: ref<write,u8>, c: bool) -> unit { if (c) { let o = replace(w, u8(5)); unit } else { unit } }
fn go(c: bool) -> u8 { let x = u8(7); loan_write(x) { |w| put(w, c) }; x }
fn main() -> unit { let a = go(true); let b = go(false); assert(a == u8(5)); assert(b == u8(7)); unit }
