export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(4) } else { usize(3) }) {
        None => {
            u32(8501)
        },
        Some(seed) => {
            loan_write(seed) { |editing|
                let buf = array_span(editing);
                if (usize(0) < len(buf)) { store(element(buf, usize(0)), u32(51)) } else { unit }
            };
            loop (current = seed, remaining = if (flag) { usize(2) } else { usize(1) }) {
                if (usize(0) < remaining) {
                    if (remaining == usize(1)) {
                        let requested = if (flag) { usize(0) } else { usize(1) };
                        let carried = match try_heap_array<u32>(requested) {
                            None => {
                                current
                            },
                            Some(fresh) => {
                                loan_write(current) { |writer|
                                    let previous = replace(writer, fresh);
                                    release_heap(previous);
                                    let buf = array_span(writer);
                                    if (usize(0) < len(buf)) { store(element(buf, usize(0)), u32(65)) } else { unit }
                                };
                                current
                            },
                        };
                        continue(carried, usize(0));
                    } else {
                        continue(current, remaining - usize(1));
                    }
                } else {
                    let value = loan_read(current) { |viewing|
                        let buf = array_span(viewing);
                        if (usize(0) < len(buf)) { read(element(buf, usize(0))) } else { u32(0) }
                    };
                    release_heap(current);
                    break value;
                }
            }
        },
    }
}
