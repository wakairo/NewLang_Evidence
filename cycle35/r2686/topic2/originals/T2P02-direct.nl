export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(2) } else { usize(1) }) {
        None => {
            u32(8201)
        },
        Some(seed) => {
            loan_write(seed) { |editing|
                let buf = array_span(editing);
                if (usize(0) < len(buf)) { store(element(buf, usize(0)), u32(47)) } else { unit }
            };
            loop (current = seed, remaining = if (flag) { usize(2) } else { usize(1) }) {
                if (usize(0) < remaining) {
                    let requested = if (usize(1) < remaining) {
                        usize(5)
                    } else {
                        usize(3)
                    };
                    let token = if (usize(1) < remaining) {
                        u32(83)
                    } else {
                        u32(89)
                    };
                    let carried = match try_heap_array<u32>(requested) {
                        None => {
                            current
                        },
                        Some(fresh) => {
                            loan_write(current) { |writer|
                                let previous = replace(writer, fresh);
                                release_heap(previous);
                                let buf = array_span(writer);
                                if (usize(0) < len(buf)) { store(element(buf, usize(0)), token) } else { unit }
                            };
                            current
                        },
                    };
                    continue(carried, remaining - usize(1));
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
