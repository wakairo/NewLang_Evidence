fn bump(r: ref<write,u8>, k: u8) -> u8 { store(r, k); k }
fn main() -> unit { let a = u8(0); let x = { bumpa(u8(1)) + bumpa(u8(2)) } * u8(2); assert(x == u8(6)) }
fn bumpa(k: u8) -> u8 { assert(k < u8(5)); k }
