fn discard_some(flag: bool) -> u32 {
    if (flag) {
        match try_allocate_one<u32>() {
            None => {
                u32(1801)
            },
            Some(_) => {
                u32(20)
            },
        }
    } else {
        match try_allocate_one<u32>() {
            None => {
                u32(1801)
            },
            Some(owned) => {
                { let OneBacking { allocation, raw } = owned;
                deallocate(allocation, raw);
                unit }; u32(20)
            },
        }
    }
}

export(c) fn r_observe(flag: bool) -> u32 {
    discard_some(flag)
}
