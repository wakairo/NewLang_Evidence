sum Pass { Empty, Left(LifetimeDomain), Right(LifetimeDomain), }
fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let slot = into_slot<u8>(raw);
            let life = lifetime_domain();
            let address = loan_read(life) { |s| initialize(slot, u8(97), s) };
            let value = loan_read(life) { |s| let p = ref_from_ptr(read, address, s); read(p) };
            assert(value == u8(97));
            let hole = loan_exclusive_read(life) { |ending| destroy(address, ending) };
            let vacant = erase_slot<u8>(hole);
            let t = Pass::Left(life);
            match t {
                Left(left) => { finalize_domain(left) },
                Empty => { unit },
                Right(right) => { finalize_domain(right) },
            };
            deallocate(allocation, vacant)
        },
    }
}
