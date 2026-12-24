fn main() -> unit { let c = true; let l = if (c) { lifetime_domain() } else { return unit; }; finalize_domain(l) }
