export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(4) } else { usize(3) }) {
        None => {
            u32(9101)
        },
        Some(seed) => {
            let index = if (flag) { usize(2) } else { usize(1) };
            let baseline_length = loan_read(seed) { |viewing| len(array_span(viewing)) };
            loop (current = seed, remaining = if (flag) { usize(2) } else { usize(1) }) {
                if (remaining == usize(0)) {
                    let item = loan_read(current) { |reader|
                        let active = array_span(reader);
                        if (index < baseline_length) {
                            read(element(active, index))
                        } else { u32(0) }
                    };
                    release_heap(current);
                    break item;
                } else {
                    if (remaining == usize(1)) {
                        let seen = loan_read(current) { |reader|
                            let active = array_span(reader);
                            if (index < len(active)) {
                                read(element(active, index))
                            } else { u32(0) }
                        };
                        match try_heap_array<u32>(if (flag) { usize(1) } else { usize(0) }) {
                            None => {
                                release_heap(current);
                                break seen;
                            },
                            Some(small) => {
                                loan_write(current) { |editor|
                                    release_heap(replace(editor, small))
                                };
                                continue(current, usize(0));
                            },
                        }
                    } else {
                        continue(current, remaining - usize(1));
                    }
                }
            }
        },
    }
}
