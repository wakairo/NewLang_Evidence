struct Own { d: LifetimeDomain, k: u8 }
fn f() -> unit { let d = lifetime_domain(); loan_read(d) { |s| unit }; finalize_domain(d) }
