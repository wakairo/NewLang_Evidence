struct Lease { n: u8, region: LifetimeDomain, location: ptr<u16>, allotment: Allocation }
fn close(l: Lease) -> u16 {
    let Lease { n, location, allotment, region } = l;
    let v = loan_read(region) { |s| let r = ref_from_ptr(read, location, s); read(r) };
    let empty = loan_exclusive_read(region) { |ending| destroy(location, ending) };
    finalize_domain(region);
    let whole = erase_slot<u16>(empty);
    deallocate(allotment, whole);
    v
}
fn main() -> unit {
    match try_allocate_one<u16>() {
        None => { unit },
        Some(seed) => {
            let OneBacking { allocation, raw } = seed;
            let slot = into_slot<u16>(raw);
            let region = lifetime_domain();
            let position = loan_read(region) { |stable| initialize(slot, u16(42), stable) };
            let got = close(Lease { n: u8(1), region: region, location: position, allotment: allocation });
            assert(got == u16(42));
        },
    }
}
