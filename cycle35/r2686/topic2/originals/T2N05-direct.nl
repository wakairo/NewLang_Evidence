fn terminate_move(owned: HeapArray<u32>) -> unit {
    release_heap(owned)
}

export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(6) } else { usize(2) }) {
        None => {
            u32(9501)
        },
        Some(seed) => {
            loop (current = seed, remaining = if (flag) { usize(2) } else { usize(1) }) {
                if (usize(0) < remaining) {
                    continue(current, remaining - usize(1));
                } else {
                    terminate_move(current);
                    break loan_read(current) { |viewing|
                        let buf = array_span(viewing);
                        if (usize(0) < len(buf)) { read(element(buf, usize(0))) } else { u32(0) }
                    };
                }
            }
        },
    }
}
