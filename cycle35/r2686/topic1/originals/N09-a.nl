struct Parcel { object: ptr<u32>, origin: Allocation, life: LifetimeDomain }

export(c) fn r_observe(flag: bool) -> u32 {
    match try_allocate_one<u32>() {
        None => {
            u32(1701)
        },
        Some(grant_1) => {
            let OneBacking { allocation: cap_1, raw: raw_1 } = grant_1;
            let fresh_1 = into_slot<u32>(raw_1);
            let life_1 = lifetime_domain();
            let p_1 = loan_read(life_1) { |stable|
                initialize(fresh_1, u32(62), stable)
            };
            let holding = Parcel { object: p_1, origin: cap_1, life: life_1 };
            {
                let Parcel { object, origin, life } = holding;
                if (flag) {
                    let vacant = loan_read(life) { |stable|
                        let actual = ref_from_ptr(read, object, stable);
                        let vacant = loan_exclusive_read(life) { |ending| destroy(object, ending) };
                        let observed = read(actual);
                        vacant
                    };
                    let recovered = erase_slot<u32>(vacant);
                    finalize_domain(life);
                    deallocate(origin, recovered);
                    unit
                } else {
                    let empty = loan_exclusive_read(life) { |ending| destroy(object, ending) };
                    let recovered = erase_slot<u32>(empty);
                    finalize_domain(life);
                    deallocate(origin, recovered);
                    unit
                }
            };
            u32(19)
        },
    }
}
