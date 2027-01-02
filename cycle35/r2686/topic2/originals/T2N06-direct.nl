export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(4) } else { usize(3) }) {
        None => {
            u32(9601)
        },
        Some(seed) => {
            loop (current = seed, remaining = if (flag) { usize(2) } else { usize(1) }) {
                if (usize(0) < remaining) {
                    loan_write(current) { |editing|
                        let buf = array_span(editing);
                        if (usize(0) < len(buf)) { store(element(buf, usize(0)), u32(7)) } else { unit }
                    };
                    continue(current, remaining - usize(1));
                } else {
                    match try_heap_array<u32>(if (flag) { usize(2) } else { usize(1) }) {
                        None => {
                            release_heap(current);
                            break u32(0);
                        },
                        Some(cleared) => {
                            let value = loan_write(current) { |editor|
                                let before = {
                                    let then_live = array_span(editor);
                                    if (usize(0) < len(then_live)) { read(element(then_live, usize(0))) } else { u32(0) }
                                };
                                if (before != u32(0)) {
                                    release_heap(replace(editor, cleared));
                                    let fresh = array_span(editor);
                                    if (usize(0) < len(fresh)) {
                                        let divisor = read(element(fresh, usize(0)));
                                        u32(42) / divisor
                                    } else { u32(0) }
                                } else {
                                    release_heap(cleared);
                                    u32(0)
                                }
                            };
                            release_heap(current);
                            break value;
                        },
                    }
                }
            }
        },
    }
}
