struct Lease { at: ptr<u16>, own: Allocation, life: LifetimeDomain }
fn f(l: Lease) -> unit { let Lease { at, own, life } = l; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; let g = loan_exclusive_read(life) { |x| destroy(at, x) }; finalize_domain(life); deallocate(own, erase_slot<u16>(e)) }
fn main() -> unit { unit }
