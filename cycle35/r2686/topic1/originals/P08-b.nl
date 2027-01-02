struct Parcel { object: ptr<u32>, origin: Allocation, life: LifetimeDomain }

fn close_parcel(holding: Parcel) -> unit {
    let Parcel { object, origin, life } = holding;
    let empty = loan_exclusive_read(life) { |ending| destroy(object, ending) };
    let recovered = erase_slot<u32>(empty);
    finalize_domain(life);
    deallocate(origin, recovered);
    unit
}

fn pass_outer(holding: Parcel) -> Parcel {
    pass_middle(holding)
}

fn pass_middle(holding: Parcel) -> Parcel {
    pass_parcel(holding)
}

fn pass_parcel(holding: Parcel) -> Parcel {
    holding
}

export(c) fn r_observe(flag: bool) -> u32 {
    match try_allocate_one<u32>() {
        None => {
            u32(801)
        },
        Some(grant_1) => {
            let OneBacking { allocation: cap_1, raw: raw_1 } = grant_1;
            let fresh_1 = into_slot<u32>(raw_1);
            let life_1 = lifetime_domain();
            let p_1 = loan_read(life_1) { |stable|
                initialize(fresh_1, u32(180), stable)
            };
                    let seed = Parcel { object: p_1, origin: cap_1, life: life_1 };
                    let carried = pass_outer(seed);
                    close_parcel(carried);
                    if (flag) {
                u32(183)
            } else {
                u32(181)
            }
        },
    }
}
