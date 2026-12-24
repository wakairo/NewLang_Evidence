fn f(s: ref<read, LifetimeDomain>, l: LifetimeDomain) -> LifetimeDomain { l }
fn main() -> unit { let o = lifetime_domain(); let q = lifetime_domain(); let l = loan_read(o) { |s| f(s, q) }; finalize_domain(l); finalize_domain(o) }
