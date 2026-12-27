struct T { x: u8 }
fn f(n: u8, d: LifetimeDomain, p: ptr<T>, al: Allocation) -> u8 { loop (i = u8(0)) { if (i < n) { continue(i + u8(1)); } else { let v = loan_exclusive_read(d) { |w| destroy(p, w) }; finalize_domain(d); deallocate(al, erase_slot<T>(v)); return i; } } }
fn main() -> unit { match try_allocate_one<T>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<T>(raw); let d = lifetime_domain(); let p = loan_read(d) { |w| initialize(e, T { x: u8(5) }, w) }; let r = f(u8(3), d, p, allocation); unit }, } }
