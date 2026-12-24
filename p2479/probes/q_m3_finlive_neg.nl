struct Lease { at: ptr<u16>, own: Allocation, life: LifetimeDomain }
fn f(l: Lease) -> Allocation { let Lease { at, own, life } = l; finalize_domain(life); own }
fn main() -> unit { let l = match try_allocate_one<u16>() { None => { return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; let life = lifetime_domain(); let sl = into_slot<u16>(raw); let p = loan_read(life) { |s| initialize(sl, u16(3), s) }; Lease { at: p, own: allocation, life: life } }, }; let o = f(l); unit }
