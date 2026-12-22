fn f(r: ref<read,u8>, p: ptr<u8>, d: ref<exclusive_read,LifetimeDomain>) -> u8 { let k = destroy(p, d); read(r) }
fn main() -> unit { unit }
