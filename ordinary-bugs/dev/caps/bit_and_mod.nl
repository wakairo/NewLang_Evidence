fn has(f: u32) -> bool { let q = f / u32(4); let r = q % u32(2); r == u32(1) }
fn main() -> unit { let y = has(u32(6)); assert(y); unit }
