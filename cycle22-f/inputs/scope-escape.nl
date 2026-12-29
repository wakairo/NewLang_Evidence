struct Reading { mark: u8, }
fn hand_off(old: LifetimeDomain, incoming: LifetimeDomain) -> LifetimeDomain {
    finalize_domain(old);
    incoming
}
fn dispose(life: LifetimeDomain, pointer: ptr<Reading>, allocation: Allocation) -> unit {
    let empty = loan_exclusive_read(life) { |end| destroy(pointer, end) };
    deallocate(allocation, erase_slot<Reading>(empty));
    finalize_domain(life)
}
fn main() -> unit {
    match try_allocate_one<Reading>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let slot = into_slot<Reading>(raw);
            let original = lifetime_domain();
            let pointer = loan_read(original) { |s| initialize(slot, Reading { mark: u8(79) }, s) };
            let old = lifetime_domain();
            let remaining = hand_off(old, original);
            let result = loan_read(remaining) { |s|
                let target = ref_from_ptr(read, pointer, s);
                target
            };
            let seen = read(result@mark);
            assert(seen == u8(79));
            match try_allocate_one<u8>() {
                None => { dispose(remaining, pointer, allocation) },
                Some(extra) => {
                    let secondary = allocation;
                    let OneBacking { allocation, raw } = extra;
                    deallocate(allocation, raw);
                    dispose(remaining, pointer, secondary)
                },
            }
        },
    }
}
