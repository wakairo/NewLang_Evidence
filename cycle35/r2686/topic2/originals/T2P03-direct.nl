struct Logbook { data: HeapArray<u32>, filled: usize }

export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(2) } else { usize(1) }) {
        None => {
            u32(8301)
        },
        Some(seed) => {
            let initial = Logbook { data: seed, filled: usize(0) };
            loop (state = initial, remaining = if (flag) { usize(4) } else { usize(3) }) {
                if (usize(0) < remaining) {
                    let marker = if (remaining == usize(1)) {
                        u32(37)
                    } else {
                        u32(12)
                    };
                    let room = loan_read(state) { |book|
                        let buffer = array_span(book@data);
                        let count = read(book@filled);
                        count < len(buffer)
                    };
                    if (room) {
                        loan_write(state) { |book|
                            let lane = array_span(book@data);
                            let at = read(book@filled);
                            if (at < len(lane)) {
                                store(element(lane, at), marker);
                                store(book@filled, at + usize(1))
                            } else { unit }
                        };
                        continue(state, remaining - usize(1));
                    } else {
                        loan_write(state) { |book|
                            let capacity = { let snapshot = array_span(book@data); len(snapshot) };
                            if (capacity < usize(12)) {
                                match try_heap_array<u32>(capacity + usize(1)) {
                                    None => {
                                        unit
                                    },
                                    Some(larger) => {
                                        let copied = loan_write(larger) { |destination|
                                            let written = array_span(destination);
                                            let source_span = array_span(book@data);
                                            if (len(source_span) <= len(written)) {
                                                copy_elements(subspan(written, usize(0), len(source_span)), source_span);
                                                true
                                            } else { false }
                                        };
                                        if (copied) {
                                            let displaced = replace(book@data, larger);
                                            release_heap(displaced);
                                            unit
                                        } else {
                                            release_heap(larger)
                                        }
                                    },
                                }
                            } else {
                                unit
                            }
                        };
                        loan_write(state) { |book|
                            let lane = array_span(book@data);
                            let at = read(book@filled);
                            if (at < len(lane)) {
                                store(element(lane, at), marker);
                                store(book@filled, at + usize(1))
                            } else { unit }
                        };
                        continue(state, remaining - usize(1));
                    }
                } else {
                    let result = loan_read(state) { |book|
                        let window = array_span(book@data);
                        let count = read(book@filled);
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
                    let Logbook { data, filled } = state;
                    release_heap(data);
                    break result;
                }
            }
        },
    }
}
