fn f(r: ref<read,u8>, d: LifetimeDomain) -> u8 { finalize_domain(d); read(r) }
fn main() -> unit { unit }
