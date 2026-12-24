fn main() -> unit {
 match try_allocate_one<u8>() {
        None => { return unit; },
        Some(x) => { let OneBacking { allocation, raw } = x; deallocate(allocation, raw) },
 };
 match try_allocate_one<u8>() {
        None => { return unit; },
        Some(g) => { let OneBacking { allocation, raw } = g; let own = allocation; let s0 = into_slot<u8>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s0, u8(1), z) }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(own, erase_slot<u8>(e)); finalize_domain(d); unit },
 } }
