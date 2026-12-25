struct Buffer { data: HeapArray<u8>, used: usize }

fn push(b: ref<write,Buffer>, x: u8) -> bool {
    let s = array_span(b@data);
    let n = read(b@used);
    if (n < len(s)) {
        store(element(s, n), x);
        store(b@used, n + usize(1));
        true
    } else { false }
}

fn total(b: ref<read,Buffer>) -> usize {
    let s = array_span(b@data);
    let n = read(b@used);
    loop (i = usize(0), sum = usize(0)) {
        if (i < n) {
            if (i < len(s)) {
                if (sum < usize(10000)) {
                    continue(i + usize(1), sum + usize(read(element(s, i))));
                } else { return sum; }
            } else { return sum; }
        } else { return sum; }
    }
}

fn close(b: Buffer) -> usize {
    let Buffer { data, used } = b;
    release_heap(data);
    used
}

fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(data) => {
            let b = Buffer { data: data, used: usize(0) };
            let p = loan_write(b) { |w| push(w, u8(200)) };
            let q = loan_write(b) { |w| push(w, u8(100)) };
            let r = loan_write(b) { |w| push(w, u8(1)) };
            let t = loan_read(b) { |v| total(v) };
            let n = close(b);
            assert(p);
            assert(q);
            let r_bit = if (r) { u8(1) } else { u8(0) };
            assert(r_bit == u8(0));
            assert(t == usize(300));
            assert(n == usize(2));
            unit
        },
    }
}
