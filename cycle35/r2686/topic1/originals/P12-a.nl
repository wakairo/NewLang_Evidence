export(c) fn r_observe(flag: bool) -> u32 {
    match try_allocate_one<u32>() {
        None => {
            u32(1201)
        },
        Some(early) => {
            match try_allocate_one<u32>() {
                None => {
                    { let OneBacking { allocation, raw } = early;
                    deallocate(allocation, raw);
                    unit };
                    u32(1202)
                },
                Some(late) => {
                    let chosen = if (flag) {
                        { let OneBacking { allocation, raw } = late;
                        deallocate(allocation, raw);
                        unit }; early
                    } else {
                        { let OneBacking { allocation, raw } = early;
                        deallocate(allocation, raw);
                        unit }; late
                    };
                    { let OneBacking { allocation, raw } = chosen;
                    deallocate(allocation, raw);
                    unit };
                    if (flag) {
                        u32(283)
                    } else {
                        u32(281)
                    }
                },
            }
        },
    }
}
