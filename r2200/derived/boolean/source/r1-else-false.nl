struct Cell { link: Option<ptr<Cell>>, datum: u8, }

fn select_original(choose_first: bool, left: OneBacking, right: OneBacking) -> OneBacking {
    let picked = if (choose_first) {
        let OneBacking { allocation, raw } = right;
        deallocate(allocation, raw);
        left
    } else {
        let OneBacking { allocation, raw } = left;
        deallocate(allocation, raw);
        return right;
    };
    let continuation_observation = u8(147);
    let resumed = picked;
    resumed
}

fn main() -> unit {
    match try_allocate_one<Cell>() {
        None => { unit },
        Some(first) => {
            match try_allocate_one<Cell>() {
                None => {
                    let OneBacking { allocation, raw } = first;
                    deallocate(allocation, raw);
                    unit
                },
                Some(second) => {
                    let choose_first = usize(11) == usize(12);
                    let chosen = select_original(choose_first, first, second);
                    let OneBacking { allocation, raw } = chosen;
                    let vacant = into_slot<Cell>(raw);
                    let life = lifetime_domain();
                    let location = loan_read(life) { |stable|
                        initialize(vacant,
                            Cell { link: Option<ptr<Cell>>::None, datum: u8(211) },
                            stable)
                    };
                    let observed_link = loan_read(life) { |stable|
                        let access = ref_from_ptr(read, location, stable);
                        read(access@link)
                    };
                    let empty = loan_exclusive_read(life) { |ending|
                        destroy(location, ending)
                    };
                    let full = erase_slot<Cell>(empty);
                    finalize_domain(life);
                    deallocate(allocation, full);
                    unit
                },
            }
        },
    }
}
