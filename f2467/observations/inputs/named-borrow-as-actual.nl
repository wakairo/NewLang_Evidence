struct Gauge { marker: u8, reading: u16, }
sum Keeper { Full(LifetimeDomain), }

fn pass(keeper: Keeper) -> Keeper {
    let transferred = keeper;
    return transferred;
}

fn inspect(p: ptr<Gauge>, stability: ref<read,LifetimeDomain>) -> u16 {
    let target = ref_from_ptr(read, p, stability);
    read(target@reading)
}

fn main() -> unit {
    match try_allocate_one<Gauge>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let slot = into_slot<Gauge>(raw);
            let original = lifetime_domain();
            let pointer = loan_read(original) { |steady|
                initialize(slot, Gauge { marker: u8(29), reading: u16(415) }, steady)
            };
            let packed = pass(Keeper::Full(original));
            let from_payload = loan_read(packed) { |whole|
                match whole {
                    Full(stability) => {
                        inspect(pointer, stability)
                    },
                }
            };
            assert(from_payload == u16(415));
            match packed {
                Full(final_owner) => {
                    let from_owner = loan_read(final_owner) { |steady|
                        let target = ref_from_ptr(read, pointer, steady);
                        read(target@reading)
                    };
                    assert(from_owner == from_payload);
                    let vacant = loan_exclusive_read(final_owner) { |ending| destroy(pointer, ending) };
                    deallocate(allocation, erase_slot<Gauge>(vacant));
                    finalize_domain(final_owner)
                },
            }
        },
    }
}
