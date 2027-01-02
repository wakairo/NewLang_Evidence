export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(3) } else { usize(1) }) {
        None => {
            u32(9401)
        },
        Some(seed) => {
            loop (current = seed, remaining = if (flag) { usize(2) } else { usize(1) }) {
                if (usize(0) < remaining) {
                    continue(current, remaining - usize(1));
                } else {
                    release_heap(current);
                    release_heap(current);
                    break u32(0);
                }
            }
        },
    }
}
