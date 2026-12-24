struct Lease { at: ptr<u16>, own: Allocation, life: LifetimeDomain }
fn close(l: Lease) -> unit { let Lease { at, own, life } = l; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; finalize_domain(life); deallocate(own, erase_slot<u16>(e)) }
fn mk(n: u8) -> u8 { let l = match try_allocate_one<u16>() { None => { return u8(0); }, Some(g) => { let OneBacking { allocation, raw } = g; let life = lifetime_domain(); let sl = into_slot<u16>(raw); let p = loan_read(life) { |s| initialize(sl, u16(3), s) }; Lease { at: p, own: allocation, life: life } }, }; close(l); n }
fn main() -> unit { let z = mk(u8(3)); assert(z == u8(3)) }
