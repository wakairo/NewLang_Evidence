fn exch(r: ref<write,u8>) -> u8 { replace(r, u8(5)) }
fn run() -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g;
 let e = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, u8(2), s) };
 let seen = loan_read(life) { |s| exch(ref_from_ptr(write, p, s)) };
 let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, f); seen }, } }
fn main() -> unit { let d = run(); assert(d == u8(2)); unit }
