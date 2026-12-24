struct Lease {
    location: ptr<u16>,
    allotment: Allocation,
    region: LifetimeDomain
}

fn main() -> unit {
    match try_allocate_one<u16>() {
        None => { unit },
        Some(seed) => {
            let OneBacking { allocation, raw } = seed;
            let slot = into_slot<u16>(raw);
            let region = lifetime_domain();
            let position = loan_read(region) { |stable|
                initialize(slot, u16(42), stable)
            };
            let lease = Lease { location: position, allotment: allocation, region: region };
            let Lease { location, allotment, region } = lease;
            let empty = loan_exclusive_read(region) { |ending|
                destroy(location, ending)
            };
            let whole = erase_slot<u16>(empty);
            finalize_domain(region);
            deallocate(allotment, whole)
        },
    }
}
