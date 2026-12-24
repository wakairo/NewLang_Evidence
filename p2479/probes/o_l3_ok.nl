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
fn wrap(a: Allocation, p: ptr<u16>, r: LifetimeDomain) -> Lease { Lease { n: u8(1), region: r, location: p, allotment: a } }
fn main() -> unit {
    match try_allocate_one<u16>() {
        None => { unit },
        Some(seed) => {
            let OneBacking { allocation, raw } = seed;
            let slot = into_slot<u16>(raw);
            let region = lifetime_domain();
            let position = loan_read(region) { |stable| initialize(slot, u16(42), stable) };
            let got = close(wrap(allocation, position, region));
            assert(got == u16(42));
        },
    }
}
