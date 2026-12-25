export(c) fn f(nonnull a: span<write,u32>, nonnull b: span<read,u32>) -> bool { if (len(b) == len(a)) { copy_elements(a, b); true } else { false } }
export(c) fn g(a: Option<span<write,u8>>, nonnull cstr t: span<read,u8>, x: Option<i32>, nonnull r: ref<read,u64>) -> i32 {
  match a { None => { i32(-1) }, Some(d) => { if (len(d) == len(t)) { copy_elements(d, t); match x { None => { i32(0) }, Some(v) => { v } } } else { i32(-2) } } } }
fn main() -> unit { unit }
