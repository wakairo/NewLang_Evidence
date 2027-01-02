struct Parcel { object: ptr<u32>, origin: Allocation, life: LifetimeDomain }

export(c) fn r_observe(flag: bool) -> u32 {
    match try_allocate_one<u32>() {
        None => {
            u32(1501)
        },
        Some(grant_1) => {
            let OneBacking { allocation: cap_1, raw: raw_1 } = grant_1;
            match try_allocate_one<u32>() {
                None => {
                    deallocate(cap_1, raw_1);
                    u32(1502)
                },
                Some(grant_2) => {
                    let OneBacking { allocation: cap_2, raw: raw_2 } = grant_2;
                    let fresh_1 = into_slot<u32>(raw_1);
                    let life_1 = lifetime_domain();
                    let p_1 = loan_read(life_1) { |stable|
                        initialize(fresh_1, u32(14), stable)
                    };
                    let fresh_2 = into_slot<u32>(raw_2);
                    let life_2 = lifetime_domain();
                    let p_2 = loan_read(life_2) { |stable|
                        initialize(fresh_2, u32(15), stable)
                    };
                    if (flag) {
                        let first = Parcel { object: p_1, origin: cap_2, life: life_1 };
                        let second = Parcel { object: p_2, origin: cap_1, life: life_2 };
                        {
                            let Parcel { object, origin, life } = first;
                            let empty = loan_exclusive_read(life) { |ending| destroy(object, ending) };
                            let recovered = erase_slot<u32>(empty);
                            finalize_domain(life);
                            deallocate(origin, recovered);
                            unit
                        };
                        {
                            let Parcel { object, origin, life } = second;
                            let empty = loan_exclusive_read(life) { |ending| destroy(object, ending) };
                            let recovered = erase_slot<u32>(empty);
                            finalize_domain(life);
                            deallocate(origin, recovered);
                            unit
                        };
                        u32(14)
                    } else {
                        let first = Parcel { object: p_1, origin: cap_1, life: life_1 };
                        let second = Parcel { object: p_2, origin: cap_2, life: life_2 };
                        {
                            let Parcel { object, origin, life } = first;
                            let empty = loan_exclusive_read(life) { |ending| destroy(object, ending) };
                            let recovered = erase_slot<u32>(empty);
                            finalize_domain(life);
                            deallocate(origin, recovered);
                            unit
                        };
                        {
                            let Parcel { object, origin, life } = second;
                            let empty = loan_exclusive_read(life) { |ending| destroy(object, ending) };
                            let recovered = erase_slot<u32>(empty);
                            finalize_domain(life);
                            deallocate(origin, recovered);
                            unit
                        };
                        u32(14)
                    }
                },
            }
        },
    }
}
