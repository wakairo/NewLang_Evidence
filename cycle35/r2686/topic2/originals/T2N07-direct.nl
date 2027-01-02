export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(2) } else { usize(1) }) {
        None => {
            u32(9701)
        },
        Some(seed) => {
            loop (current = seed, later = false) {
                if (later) {
                    release_heap(current);
                    break u32(0);
                } else {
                    match try_heap_array<u32>(if (flag) { usize(5) } else { usize(3) }) {
                        None => {
                            release_heap(current);
                            break u32(0);
                        },
                        Some(replacement) => {
                            continue(replacement, true);
                        },
                    }
                }
            }
        },
    }
}
