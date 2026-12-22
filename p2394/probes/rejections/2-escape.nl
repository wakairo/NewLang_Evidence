sum S { A, B(u8), C }
fn f(r: ref<write,S>) -> ref<read,u8> { match r { A => { return r; }, B(p) => { return p; }, C => { return r; }, } }
 fn main() -> unit { unit }
