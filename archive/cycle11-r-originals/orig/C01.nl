struct Cell { on: bool, count: u16 }

fn main() -> unit {
    match try_heap_array<Cell>(usize(5)) {
        None => { unit },
        Some(cells) => {
            let clean = loan_read(cells) { |r|
                let s = array_span(r);
                loop (i = usize(0)) {
                    if (i < len(s)) {
                        let c = read(element(s, i));
                        if (c@on) { break false; } else { };
                        if (c@count != u16(0)) { break false; } else { };
                        continue(i + usize(1));
                    } else { break i == usize(5); }
                }
            };
            loan_write(cells) { |w|
                let s = array_span(w);
                loop (i = usize(0), k = u16(100)) {
                    if (i < len(s)) {
                        store(element(s, i), Cell { on: true, count: k });
                        if (k < u16(1000)) { continue(i + usize(1), k + u16(1)); } else { break unit; }
                    } else { break unit; }
                }
            };
            let last = loan_read(cells) { |r|
                let s = array_span(r);
                if (usize(4) < len(s)) { read(element(s, usize(4))) } else { Cell { on: false, count: u16(0) } }
            };
            let first = loan_read(cells) { |r|
                let s = array_span(r);
                if (usize(0) < len(s)) { read(element(s, usize(0))) } else { Cell { on: false, count: u16(0) } }
            };
            release_heap(cells);
            assert(clean);
            assert(last@on);
            assert(last@count == u16(104));
            assert(first@count == u16(100));
            unit
        },
    }
}
