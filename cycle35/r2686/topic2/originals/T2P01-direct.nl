export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(2) } else { usize(1) }) {
        None => {
            u32(8101)
        },
        Some(seed) => {
            let received = loop (current = seed, remaining = if (flag) { usize(3) } else { usize(2) }) {
                if (usize(0) < remaining) {
                    loan_write(current) { |writer|
                        let view = array_span(writer);
                        if (usize(0) < len(view)) {
                            let cell = element(view, usize(0));
                            let before = read(cell);
                            if (before <= u32(240)) { store(cell, before + u32(7)) } else { unit }
                        } else { unit }
                    };
                    continue(current, remaining - usize(1));
                } else {
                    break current;
                }
            };
            let value = loan_read(received) { |viewing|
                let buf = array_span(viewing);
                if (usize(0) < len(buf)) { read(element(buf, usize(0))) } else { u32(0) }
            };
            release_heap(received);
            value
        },
    }
}
