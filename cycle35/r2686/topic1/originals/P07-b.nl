struct Wire { forward: Option<ptr<Wire>>, stamp: u32 }

fn get_forward(head: ref<read,Wire>) -> Option<ptr<Wire>> {
    read(head@forward)
}

fn follow_route(flag: bool) -> u32 {
    match try_allocate_one<Wire>() {
        None => {
            u32(701)
        },
        Some(grant_1) => {
            let OneBacking { allocation: cap_1, raw: raw_1 } = grant_1;
            match try_allocate_one<Wire>() {
                None => {
                    deallocate(cap_1, raw_1);
                    u32(702)
                },
                Some(grant_2) => {
                    let OneBacking { allocation: cap_2, raw: raw_2 } = grant_2;
                    match try_allocate_one<Wire>() {
                        None => {
                            deallocate(cap_2, raw_2);
                            deallocate(cap_1, raw_1);
                            u32(703)
                        },
                        Some(grant_3) => {
                            let OneBacking { allocation: cap_3, raw: raw_3 } = grant_3;
                            let fresh_3 = into_slot<Wire>(raw_3);
                                    let life_3 = lifetime_domain();
                                    let p_3 = loan_read(life_3) { |stable|
                                        initialize(fresh_3, Wire { forward: Option<ptr<Wire>>::None, stamp: if (flag) {
                                u32(219)
                            } else {
                                u32(212)
                            } }, stable)
                                    };
                            let fresh_2 = into_slot<Wire>(raw_2);
                            let life_2 = lifetime_domain();
                            let p_2 = loan_read(life_2) { |stable|
                                initialize(fresh_2, Wire { forward: Option<ptr<Wire>>::Some(p_3), stamp: u32(143) }, stable)
                            };
                            let fresh_1 = into_slot<Wire>(raw_1);
                            let life_1 = lifetime_domain();
                            let p_1 = loan_read(life_1) { |stable|
                                initialize(fresh_1, Wire { forward: Option<ptr<Wire>>::Some(p_2), stamp: u32(127) }, stable)
                            };
                            let result = match loan_read(life_1) { |stable|
                                let actual = ref_from_ptr(read, p_1, stable);
                                get_forward(actual)
                            } {
                                None => {
                                    u32(107)
                                },
                                Some(middle) => {
                                    match loan_read(life_2) { |stable|
                                        let actual = ref_from_ptr(read, middle, stable);
                                        get_forward(actual)
                                    } {
                                        None => {
                                            u32(117)
                                        },
                                        Some(leaf) => {
                                            loan_read(life_3) { |stable|
                                                let actual = ref_from_ptr(read, leaf, stable);
                                                read(actual@stamp)
                                            }
                                        },
                                    }
                                },
                            };
                            {
                                let empty = loan_exclusive_read(life_2) { |ending| destroy(p_2, ending) };
                                let recovered = erase_slot<Wire>(empty);
                                finalize_domain(life_2);
                                deallocate(cap_2, recovered);
                                unit
                            };
                            {
                                let empty = loan_exclusive_read(life_3) { |ending| destroy(p_3, ending) };
                                let recovered = erase_slot<Wire>(empty);
                                finalize_domain(life_3);
                                deallocate(cap_3, recovered);
                                unit
                            };
                            {
                                let empty = loan_exclusive_read(life_1) { |ending| destroy(p_1, ending) };
                                let recovered = erase_slot<Wire>(empty);
                                finalize_domain(life_1);
                                deallocate(cap_1, recovered);
                                unit
                            };
                            result
                        },
                    }
                },
            }
        },
    }
}

fn open_route(flag: bool) -> u32 {
    follow_route(flag)
}

export(c) fn r_observe(flag: bool) -> u32 {
    open_route(flag)
}
