fn main() -> unit {
    let first = try_allocate_one<u32>();
    match first {
        None => { unit },
        Some(a) => {
            let OneBacking { allocation, raw } = a;
            deallocate(allocation, raw)
        },
    };
    let second = try_allocate_one<i32>();
    match second {
        None => { unit },
        Some(b) => {
            let OneBacking { allocation, raw } = b;
            let slot = into_slot<i32>(raw);
            let life = lifetime_domain();
            let value_ptr = loan_read(life) { |stable| initialize(slot, i32(-37), stable) };
            let seen = loan_read(life) { |stable|
                let r = ref_from_ptr(read, value_ptr, stable);
                read(r)
            };
            assert(seen == i32(-37));
            let empty = loan_exclusive_read(life) { |ending| destroy(value_ptr, ending) };
            let raw_again = erase_slot<i32>(empty);
            finalize_domain(life);
            deallocate(allocation, raw_again)
        },
    }
}
