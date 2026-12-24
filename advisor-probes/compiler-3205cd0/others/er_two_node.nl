struct N { v: u8, next: Option<ptr<N>> }
fn main() -> unit {
 match try_allocate_one<N>() {
        None => { return unit; },
        Some(x) => { let OneBacking { allocation, raw } = x; deallocate(allocation, raw) },
 };
 match try_allocate_one<N>() {
        None => { return unit; },
        Some(g) => { let OneBacking { allocation, raw } = g; let own = allocation; let s0 = into_slot<N>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s0, N { v: u8(1), next: Option<ptr<N>>::None }, z) }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(own, erase_slot<N>(e)); finalize_domain(d); unit },
 } }
