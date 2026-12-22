fn put(w: ref<write,u8>, c: bool) -> unit { if (c) { let o = replace(w, u8(5)); unit } else { unit } }
sum S { N, V(u8) }
fn go(r: ref<write,S>, c: bool) -> unit { match r { N => { unit }, V(w) => { put(w, c) }, } }
fn main() -> unit { let x = S::V(u8(7)); loan_write(x) { |r| go(r, true) }; let k = match x { N => { u8(0) }, V(p) => { p } }; assert(k == u8(5)); unit }
