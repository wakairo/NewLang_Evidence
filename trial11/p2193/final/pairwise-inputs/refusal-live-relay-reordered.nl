struct Cell { link: Option<ptr<Cell>>, data: u8, }

fn end_tail(
    tail_ptr: ptr<Cell>,
    tail_allocation: Allocation,
    tail_life: LifetimeDomain
) -> unit {
    loan_read(tail_life) { |stable_t|
        let tail_r = ref_from_ptr(read, tail_ptr, stable_t);
        unit
    };
    let empty_t = loan_exclusive_read(tail_life) { |ending_t|
        destroy(tail_ptr, ending_t)
    };
    let full_t = erase_slot<Cell>(empty_t);
    finalize_domain(tail_life);
    deallocate(tail_allocation, full_t);
    unit
}

fn main() -> unit {
    match try_allocate_one<Cell>() {
        None => { unit },
        Some(head_bundle) => {
            let OneBacking { allocation, raw } = head_bundle;
            let allocation_h = allocation;
            let vacant_h = into_slot<Cell>(raw);
            let life_h = lifetime_domain();
            let ptr_h = loan_read(life_h) { |stable_h|
                initialize(vacant_h,
                    Cell { link: Option<ptr<Cell>>::None, data: u8(1) },
                    stable_h)
            };

            match try_allocate_one<Cell>() {
                None => {
                    let empty_h = loan_exclusive_read(life_h) { |ending_h|
                        destroy(ptr_h, ending_h)
                    };
                    let full_h = erase_slot<Cell>(empty_h);
                    finalize_domain(life_h);
                    deallocate(allocation_h, full_h);
                    unit
                },
                Some(tail_bundle) => {
                    let OneBacking { allocation, raw } = tail_bundle;
                    let allocation_t = allocation;
                    let vacant_t = into_slot<Cell>(raw);
                    let life_t = lifetime_domain();
                    let ptr_t = loan_read(life_t) { |stable_t|
                        initialize(vacant_t,
                            Cell { link: Option<ptr<Cell>>::None,
                                   data: u8(2) },
                            stable_t)
                    };
                    let old_none = loan_read(life_h) { |stable_h|
                        let head_w = ref_from_ptr(write, ptr_h, stable_h);
                        replace(head_w@link,
                            Option<ptr<Cell>>::Some(ptr_t))
                    };
                    let detached = loan_read(life_h) { |stable_h|
                        let head_w2 = ref_from_ptr(write, ptr_h, stable_h);
                        detach(
                            head_w2@link, ptr_t, allocation_t, life_t)
                    };
let receiver_0 = relay(detached);
let receiver_1 = relay(receiver_0);


                    let custody = Option<LiveTail>::None;

                    let admit_flag = Option<ptr<Cell>>::Some(ptr_h);
                    match admit_flag {
                        None => {
                            loan_write(custody) { |sink|
                                recipient_adopt(sink, receiver_1)
                            };
                            unit
                        },
                        Some(reason) => {
                            let LiveTail {
                                owned_ptr, owned_allocation, owned_domain
                            } = receiver_1;
                            end_tail(
                                owned_ptr, owned_allocation, owned_domain);
                            unit
                        },
                    };

                    let recovered = loan_write(custody) { |sink|
                        replace(sink, Option<LiveTail>::None)
                    };
                    match recovered {
                        None => { unit },
                        Some(saved) => {
                            let LiveTail {
                                owned_ptr, owned_allocation, owned_domain
                            } = saved;
                            end_tail(
                                owned_ptr, owned_allocation, owned_domain);
                            unit
                        },
                    };

                    match custody {
                        None => { unit },
                    };

                    let empty_h = loan_exclusive_read(life_h) { |ending_h|
                        destroy(ptr_h, ending_h)
                    };
                    let full_h = erase_slot<Cell>(empty_h);
                    finalize_domain(life_h);
                    deallocate(allocation_h, full_h);
                    unit
                },
            }
        },
    }
}

fn relay(operand: LiveTail) -> LiveTail { let transferred = operand; return transferred; }

fn detach(
    head_link: ref<write, Option<ptr<Cell>>>,
    p: ptr<Cell>, a: Allocation, d: LifetimeDomain
) -> LiveTail {
    let old_link = replace(head_link, Option<ptr<Cell>>::None);
    let owned = LiveTail {
        owned_domain: d, owned_ptr: p, owned_allocation: a
    };
    owned
}

fn recipient_adopt(
    sink: ref<write, Option<LiveTail>>,
    detached: LiveTail
) -> unit {
    let displaced = replace(
        sink, Option<LiveTail>::Some(detached));
    match displaced {
        None => { unit },
    };
    unit
}

