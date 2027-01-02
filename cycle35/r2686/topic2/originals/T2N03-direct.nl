export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(3) } else { usize(2) }) {
        None => {
            u32(9301)
        },
        Some(seed) => {
            loop (current = seed, remaining = if (flag) { usize(2) } else { usize(1) }) {
                if (usize(0) < remaining) {
                    continue(current, remaining - usize(1));
                } else {
                    if (flag) {
                        break u32(9303);
                    } else {
                        release_heap(current);
                        break u32(0);
                    }
                }
            }
        },
    }
}
