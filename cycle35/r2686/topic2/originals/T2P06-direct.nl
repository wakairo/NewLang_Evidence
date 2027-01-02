struct Duplex { left: HeapArray<u32>, right: HeapArray<u32>, reference: u32 }

export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(3) } else { usize(2) }) {
        None => {
            u32(8601)
        },
        Some(seed) => {
            match try_heap_array<u32>(if (flag) { usize(2) } else { usize(1) }) {
                None => {
                    release_heap(seed);
                    u32(8602)
                },
                Some(other) => {
                    let anchor = if (flag) { u32(43) } else { u32(41) };
                    loan_write(seed) { |editing|
                        let buf = array_span(editing);
                        if (usize(0) < len(buf)) { store(element(buf, usize(0)), anchor) } else { unit }
                    };
                    loan_write(other) { |editing|
                        let buf = array_span(editing);
                        if (usize(0) < len(buf)) { store(element(buf, usize(0)), u32(61)) } else { unit }
                    };
                    let initial = Duplex { left: seed, right: other, reference: anchor };
                    let received = loop (state = initial, remaining = if (flag) { usize(2) } else { usize(1) }) {
                        if (remaining == usize(1)) {
                            match try_heap_array<u32>(if (flag) { usize(6) } else { usize(4) }) {
                                None => {
                                    unit
                                },
                                Some(fresh) => {
                                    loan_write(state) { |box|
                                        let discarded = replace(box@right, fresh);
                                        release_heap(discarded);
                                        let target = array_span(box@right);
                                        if (usize(0) < len(target)) { store(element(target, usize(0)), u32(67)) } else { unit }
                                    }
                                },
                            };
                            continue(state, usize(0));
                        } else {
                            if (usize(1) < remaining) {
                                continue(state, remaining - usize(1));
                            } else {
                                break state;
                            }
                        }
                    };
                    let value = loan_read(received) { |box|
                        let a = array_span(box@left);
                        let b = array_span(box@right);
                        if (usize(0) < len(a) && usize(0) < len(b)) {
                            let first = read(element(a, usize(0)));
                            let second = read(element(b, usize(0)));
                            if (first == read(box@reference)) { second } else { u32(9906) }
                        } else { u32(9905) }
                    };
                    let Duplex { left, right, reference } = received;
                    release_heap(right);
                    release_heap(left);
                    value
                },
            }
        },
    }
}
