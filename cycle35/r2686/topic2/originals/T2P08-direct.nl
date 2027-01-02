struct Gauge { data: HeapArray<u32>, oracular: u32 }

export(c) fn r_observe(flag: bool) -> u32 {
    match try_heap_array<u32>(if (flag) { usize(4) } else { usize(2) }) {
        None => {
            u32(8801)
        },
        Some(seed) => {
            let entry = Gauge { data: seed, oracular: u32(0) };
            let received = loop (meter = entry, remaining = if (flag) { usize(3) } else { usize(2) }) {
                if (usize(0) < remaining) {
                    if (remaining == usize(1)) {
                        let mark = if (flag) { u32(103) } else { u32(101) };
                        loan_write(meter) { |gauge|
                            let cells = array_span(gauge@data);
                            if (usize(0) < len(cells)) {
                                store(element(cells, usize(0)), mark);
                                store(gauge@oracular, mark)
                            } else { unit }
                        };
                        continue(meter, usize(0));
                    } else {
                        let mark = u32(99);
                        loan_write(meter) { |gauge|
                            let cells = array_span(gauge@data);
                            if (usize(0) < len(cells)) {
                                store(element(cells, usize(0)), mark);
                                store(gauge@oracular, mark)
                            } else { unit }
                        };
                        continue(meter, remaining - usize(1));
                    }
                } else {
                    break meter;
                }
            };
            let result = loan_read(received) { |gauge|
                let cells = array_span(gauge@data);
                let expected = read(gauge@oracular);
                if (usize(0) < len(cells)) {
                    let actual = read(element(cells, usize(0)));
                    if (actual == expected) { actual } else { u32(9904) }
                } else { u32(0) }
            };
            let Gauge { data, oracular } = received;
            release_heap(data);
            result
        },
    }
}
