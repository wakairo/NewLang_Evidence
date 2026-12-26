fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
fn set_last(row: ref<write,Array<u8,4>>, v: u8) -> unit {
    let s = array_span(row);
    store(element(s, usize(3)), v)
}
fn row_total(row: Array<u8,4>) -> usize {
    loan_read(row) { |r| total(array_span(r)) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<Array<u8,4>>(usize(3)) {
        None => { usize(4242) },
        Some(d) => {
            loan_write(d) { |w|
                let rows = array_span(w);
                store(element(rows, usize(1)), Array<u8,4>{x, x, u8(1), u8(0)});
                store(element(rows, usize(2)), Array<u8,4>{u8(0),u8(0),u8(0),u8(50)})
            };
            let t = loan_read(d) { |r|
                let rows = array_span(r);
                let mid = row_total(read(element(rows, usize(1))));
                let end = row_total(read(element(rows, usize(2))));
                add_cap(mid, end)
            };
            release_heap(d);
            add_cap(t, len(s))
        },
    }
}
