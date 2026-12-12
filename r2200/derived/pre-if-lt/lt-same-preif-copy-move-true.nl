struct Cell { link: Option<ptr<Cell>>, datum: u8, }

fn detach(link: ref<write, Option<ptr<Cell>>>, loc: ptr<Cell>,
          held: Allocation, domain: LifetimeDomain) -> LiveTail {
    let previous = replace(link, Option<ptr<Cell>>::None);
    return LiveTail { owned_ptr: loc, owned_allocation: held, owned_domain: domain };
}

fn terminate(loc: ptr<Cell>, held: Allocation, domain: LifetimeDomain) -> unit {
    loan_read(domain) { |stable|
        let access = ref_from_ptr(read, loc, stable);
        unit
    };
    let empty = loan_exclusive_read(domain) { |ending|
        destroy(loc, ending)
    };
    let full = erase_slot<Cell>(empty);
    finalize_domain(domain);
    deallocate(held, full);
    unit
}

fn main() -> unit {
    match try_allocate_one<Cell>() {
        None => { unit },
        Some(first) => {
            let OneBacking { allocation, raw } = first;
            let head_owner = allocation;
            let head_vacant = into_slot<Cell>(raw);
            let head_life = lifetime_domain();
            let head_loc = loan_read(head_life) { |stable|
                initialize(head_vacant,
                    Cell { link: Option<ptr<Cell>>::None, datum: u8(59) },
                    stable)
            };
            match try_allocate_one<Cell>() {
                None => {
                    let empty = loan_exclusive_read(head_life) { |ending|
                        destroy(head_loc, ending)
                    };
                    let full = erase_slot<Cell>(empty);
                    finalize_domain(head_life);
                    deallocate(head_owner, full);
                    unit
                },
                Some(second) => {
                    let OneBacking { allocation, raw } = second;
                    let tail_owner = allocation;
                    let tail_vacant = into_slot<Cell>(raw);
                    let tail_life = lifetime_domain();
                    let tail_loc = loan_read(tail_life) { |stable|
                        initialize(tail_vacant,
                            Cell { link: Option<ptr<Cell>>::None, datum: u8(167) },
                            stable)
                    };
                    let previous = loan_read(head_life) { |stable|
                        let write_head = ref_from_ptr(write, head_loc, stable);
                        replace(write_head@link, Option<ptr<Cell>>::Some(tail_loc))
                    };
                    let committed = loan_read(head_life) { |stable|
                        let read_head = ref_from_ptr(read, head_loc, stable);
                        read(read_head@link)
                    };
                    match committed {
                        None => { unit },
                        Some(location) => {
                            loan_read(tail_life) { |stable|
                                let tail_access = ref_from_ptr(read, location, stable);
                                unit
                            }
                        },
                    };
                    let packet = loan_read(head_life) { |stable|
                        let write_head = ref_from_ptr(write, head_loc, stable);
                        detach(write_head@link, tail_loc, tail_owner, tail_life)
                    };
                    let choose_first = usize(11) == usize(11);
                    let spare_measure = u8(173);
                    let incoming_tail = packet;
                    let delivery = if (choose_first) {
                        incoming_tail
                    } else {
                        incoming_tail
                    };
                    let LiveTail { owned_ptr, owned_allocation, owned_domain } = delivery;
                    terminate(owned_ptr, owned_allocation, owned_domain);
                    let empty = loan_exclusive_read(head_life) { |ending|
                        destroy(head_loc, ending)
                    };
                    let full = erase_slot<Cell>(empty);
                    finalize_domain(head_life);
                    deallocate(head_owner, full);
                    unit
                },
            }
        },
    }
}
