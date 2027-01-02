export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(4) } else { usize(1) }) {
        None => {
            u32(9801)
        },
        Some(seed) => {
            match try_heap_array<u32>(if (flag) { usize(3) } else { usize(2) }) {
                None => {
                    release_heap(seed);
                    u32(9802)
                },
                Some(spare) => {
                    loop (first = seed, second = spare, later = false) {
                        if (later) {
                            release_heap(second);
                            release_heap(first);
                            break u32(0);
                        } else {
                            release_heap(second);
                            continue(first, first, true);
                        }
                    }
                },
            }
        },
    }
}
