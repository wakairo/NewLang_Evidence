struct Wire { forward: Option<ptr<Wire>>, stamp: u32 }

fn get_forward(head: ref<read,Wire>) -> Option<ptr<Wire>> {
    read(head@forward)
}

fn follow_route(flag: bool) -> u32 {
    match try_allocate_one<Wire>() {
        None => {
            u32(601)
        },
        Some(grant_1) => {
            let OneBacking { allocation: cap_1, raw: raw_1 } = grant_1;
            match try_allocate_one<Wire>() {
                None => {
                    deallocate(cap_1, raw_1);
                    u32(602)
                },
                Some(grant_2) => {
                    let OneBacking { allocation: cap_2, raw: raw_2 } = grant_2;
                    let fresh_2 = into_slot<Wire>(raw_2);
                    let life_2 = lifetime_domain();
                    let p_2 = loan_read(life_2) { |stable|
                        initialize(fresh_2, Wire { forward: Option<ptr<Wire>>::None, stamp: u32(103) }, stable)
                    };
                    let fresh_1 = into_slot<Wire>(raw_1);
                    let life_1 = lifetime_domain();
                    let p_1 = loan_read(life_1) { |stable|
                        initialize(fresh_1, Wire { forward: Option<ptr<Wire>>::Some(p_2), stamp: u32(97) }, stable)
                    };
                    let result = match loan_read(life_1) { |stable|
                        let actual = ref_from_ptr(read, p_1, stable);
                        get_forward(actual)
                    } {
                        None => {
                            u32(106)
                        },
                        Some(target) => {
                            loan_read(life_2) { |stable|
                                let actual = ref_from_ptr(write, target, stable);
                                let former = replace(actual@stamp, if (flag) {
                                    u32(169)
                                } else {
                                    u32(142)
                                });
                                read(actual@stamp)
                            }
                        },
                    };
                    {
                        let empty = loan_exclusive_read(life_1) { |ending| destroy(p_1, ending) };
                        let recovered = erase_slot<Wire>(empty);
                        finalize_domain(life_1);
                        deallocate(cap_1, recovered);
                        unit
                    };
                    {
                        let empty = loan_exclusive_read(life_2) { |ending| destroy(p_2, ending) };
                        let recovered = erase_slot<Wire>(empty);
                        finalize_domain(life_2);
                        deallocate(cap_2, recovered);
                        unit
                    };
                    result
                },
            }
        },
    }
}

export(c) fn r_observe(flag: bool) -> u32 {
    follow_route(flag)
}
