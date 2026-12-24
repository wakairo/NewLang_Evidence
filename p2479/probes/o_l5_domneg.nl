struct Lease { location: ptr<u16>, allotment: Allocation, region: LifetimeDomain }
fn close(l: Lease) -> unit {
    let Lease { location, allotment, region } = l;
    let empty = loan_exclusive_read(region) { |ending| destroy(location, ending) };
    finalize_domain(region);
    let whole = erase_slot<u16>(empty);
    deallocate(allotment, whole)
}
fn main() -> unit {
    match try_allocate_one<u16>() {
        None => { unit },
        Some(seed) => {
            match try_allocate_one<u16>() {
                None => { let OneBacking { allocation, raw } = seed; deallocate(allocation, raw) },
                Some(other) => {
                    let OneBacking { allocation, raw } = seed;
                    let a1 = allocation;
                    let slot = into_slot<u16>(raw);
                    let region = lifetime_domain(); let q = lifetime_domain();
                    let p1 = loan_read(region) { |stable| initialize(slot, u16(42), stable) };
                    { 
                      let OneBacking { allocation, raw } = other;
                      let slot = into_slot<u16>(raw);
                      let region2 = lifetime_domain();
                      let p2 = loan_read(region2) { |stable| initialize(slot, u16(43), stable) };
                      close(Lease { location: p1, allotment: a1, region: q });
                      close(Lease { location: p2, allotment: allocation, region: region2 })
                    }
                },
            }
        },
    }
}
