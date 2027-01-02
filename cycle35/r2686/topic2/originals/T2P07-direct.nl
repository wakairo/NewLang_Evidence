export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(2) } else { usize(1) }) {
        None => {
            u32(8701)
        },
        Some(seed) => {
            loan_write(seed) { |editing|
                let buf = array_span(editing);
                if (usize(0) < len(buf)) { store(element(buf, usize(0)), u32(71)) } else { unit }
            };
            loop (current = seed, remaining = if (flag) { usize(1) } else { usize(2) }) {
                if (usize(0) < remaining) {
                    match try_heap_array<u32>(if (usize(1) < remaining) {
                        usize(5)
                    } else {
                        usize(3)
                    }) {
                        None => {
                            let previous = loan_read(current) { |viewing|
                                let buf = array_span(viewing);
                                if (usize(0) < len(buf)) { read(element(buf, usize(0))) } else { u32(0) }
                            };
                            release_heap(current);
                            return previous;
                        },
                        Some(fresh) => {
                            loan_write(fresh) { |editing|
                                let buf = array_span(editing);
                                if (usize(0) < len(buf)) { store(element(buf, usize(0)), u32(79)) } else { unit }
                            };
                            release_heap(current);
                            if (flag) {
                                let output = loan_read(fresh) { |viewing|
                                    let buf = array_span(viewing);
                                    if (usize(0) < len(buf)) { read(element(buf, usize(0))) } else { u32(0) }
                                };
                                release_heap(fresh);
                                return output;
                            } else {
                                continue(fresh, remaining - usize(1));
                            }
                        },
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
