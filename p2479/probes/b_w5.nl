fn e(l: LifetimeDomain) -> LifetimeDomain { l }
fn ea(a: Allocation) -> Allocation { a }
fn main() -> unit { let g = match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(ea(ea(allocation)), erase_slot<u16>(into_slot<u16>(raw))) }
