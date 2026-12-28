fn f(c: ref<write,u32>, d: u32) -> u32 { let v = read(c); if (d == u32(0) || v == u32(0)) { store(c, u32(0)); u32(1) } else { let r = f(c, d - u32(1)); u32(10) / read(c) } }
fn main() -> unit { unit }
