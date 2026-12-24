sum Keep { Held(LifetimeDomain), }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let own = allocation; let s0 = into_slot<u8>(raw);
 let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s0, u8(7), z) }; let k = Keep::Held(d);
 loan_read(k) { |w| match w { Held(s) => { match k { Held(l) => { finalize_domain(l) }, } }, } };
 let e = u8(0); unit }, } }
