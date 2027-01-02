export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(5) } else { usize(3) }) {
        None => {
            u32(9201)
        },
        Some(seed) => {
            loop (current = seed, remaining = if (flag) { usize(2) } else { usize(1) }) {
                if (usize(0) < remaining) {
                    continue(current, remaining - usize(1));
                } else {
                    match try_heap_array<u32>(if (flag) { usize(2) } else { usize(1) }) {
                        None => {
                            release_heap(current);
                            break u32(0);
                        },
                        Some(replacement) => {
                            loan_write(current) { |editor|
                                let retained = array_span(editor);
                                release_heap(replace(editor, replacement));
                                len(retained)
                            };
                            release_heap(current);
                            break u32(0);
                        },
                    }
                }
            }
        },
    }
}
