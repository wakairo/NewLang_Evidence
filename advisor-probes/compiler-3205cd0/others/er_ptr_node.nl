struct N { v: u8, next: Option<ptr<N>> }
fn main() -> unit {
 let d = lifetime_domain(); let got = match try_allocate_one<N>() {
        None => { finalize_domain(d); return unit; },
        Some(g) => { let OneBacking { allocation, raw } = g; let own = allocation; let s0 = into_slot<N>(raw); let p = loan_read(d) { |z| initialize(s0, N { v: u8(1), next: Option<ptr<N>>::None }, z) }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(own, erase_slot<N>(e)); u8(5) },
 }; finalize_domain(d); assert(got == u8(5)); unit }
