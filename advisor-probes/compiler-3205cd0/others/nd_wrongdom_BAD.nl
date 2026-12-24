sum Keep { Held(LifetimeDomain), }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let own = allocation; let s0 = into_slot<u8>(raw);
 let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s0, u8(7), z) }; let k = Keep::Held(d);
 let d2 = Keep::Held(lifetime_domain()); let v = loan_read(d2) { |w| match w { Held(s) => { let r = ref_from_ptr(read, p, s); read(r) }, } }; match d2 { Held(m) => { finalize_domain(m) }, };
 match k { Held(l) => { let e = loan_exclusive_read(l) { |z| destroy(p, z) }; deallocate(own, erase_slot<u8>(e)); finalize_domain(l) }, } }, } }
