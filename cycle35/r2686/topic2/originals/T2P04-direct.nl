export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(2) } else { usize(1) }) {
        None => {
            u32(8401)
        },
        Some(seed) => {
            loop (current = seed, used = usize(0), remaining = if (flag) { usize(5) } else { usize(4) }) {
                if (usize(0) < remaining) {
                    let capacity = loan_read(current) { |viewing| len(array_span(viewing)) };
                    let chosen = if (used < capacity) {
                        current
                    } else {
                        if (capacity < usize(12)) {
                            match try_heap_array<u32>(capacity + usize(2)) {
                                None => {
                                    current
                                },
                                Some(larger) => {
                                    let copied = loan_read(current) { |saved|
                                        loan_write(larger) { |destination|
                                            let written = array_span(destination);
                                            let source_span = array_span(saved);
                                            if (len(source_span) <= len(written)) {
                                                copy_elements(subspan(written, usize(0), len(source_span)), source_span);
                                                true
                                            } else { false }
                                        }
                                    };
                                    if (copied) { release_heap(current); larger } else { release_heap(larger); current }
                                },
                            }
                        } else {
                            current
                        }
                    };
                    let mark = if (remaining == usize(1)) {
                        u32(53)
                    } else {
                        u32(17)
                    };
                    let new_used = loan_write(chosen) { |writer|
                        let buf = array_span(writer);
                        if (used < len(buf)) {
                            store(element(buf, used), mark);
                            used + usize(1)
                        } else { used }
                    };
                    continue(chosen, new_used, remaining - usize(1));
                } else {
                    let value = loan_read(current) { |viewing|
                        let window = array_span(viewing);
                        let count = used;
                        if (usize(0) < count && count <= usize(12)) {
                            let last = count - usize(1);
                            if (last < len(window) && usize(0) < len(window)) {
                                let a = read(element(window, usize(0)));
                                let b = read(element(window, last));
                                if (a <= u32(60) && b <= u32(60)) {
                                    let count_code = u32(count) * u32(1000);
                                    let leading = a * u32(64);
                                    let base = count_code + leading;
                                    base + b
                                } else { u32(9908) }
                            } else { u32(9907) }
                        } else { u32(0) }
                    };
                    release_heap(current);
                    break value;
                }
            }
        },
    }
}
