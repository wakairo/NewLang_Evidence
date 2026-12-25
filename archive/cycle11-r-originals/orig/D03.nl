fn digit(d: u8) -> u8 {
    if (d < u8(10)) { u8(48) + d } else {
        if (d < u8(16)) { u8(55) + d } else { u8(63) }
    }
}

fn write_hex(d: span<write,u8>, src: span<read,u8>) -> unit {
    loop (i = usize(0), o = usize(0)) {
        if (i < len(src)) {
            let v = read(element(src, i));
            if (o < len(d)) {
                store(element(d, o), digit(v / u8(16)));
                let p = o + usize(1);
                if (p < len(d)) {
                    store(element(d, p), digit(v % u8(16)));
                    let q = p + usize(1);
                    if (q < len(d)) {
                        store(element(d, q), u8(58));
                        continue(i + usize(1), q + usize(1));
                    } else { break unit; }
                } else { break unit; }
            } else { break unit; }
        } else { break unit; }
    };
    if (len(d) > usize(0)) {
        let last = len(d) - usize(1);
        store(element(d, last), u8(0));
    } else { };
    unit
}

fn hex_text(src: span<read,u8>) -> Option<HeapArray<u8>> {
    let n = len(src);
    if (n == usize(0)) { return try_heap_array<u8>(usize(1)); } else { };
    if (n > usize(1000000)) { return Option<HeapArray<u8>>::None; } else { };
    match try_heap_array<u8>(n * usize(3)) {
        None => { Option<HeapArray<u8>>::None },
        Some(out) => {
            loan_write(out) { |w| write_hex(array_span(w), src) };
            Option<HeapArray<u8>>::Some(out)
        },
    }
}

fn same(a: span<read,u8>, b: span<read,u8>) -> bool {
    loop (i = usize(0)) {
        if (i < len(a)) {
            if (i < len(b)) {
                if (read(element(a, i)) == read(element(b, i))) { continue(i + usize(1)); } else { return false; }
            } else { return false; }
        } else { return len(a) == len(b); }
    }
}

fn check(src: span<read,u8>, want: span<read,u8>) -> unit {
    match hex_text(src) {
        None => { unit },
        Some(out) => {
            let good = loan_read(out) { |r| same(array_span(r), want) };
            release_heap(out);
            assert(good);
            unit
        },
    }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let blank = Array<u8,1>{u8(0)};
    let raw = Array<u8,2>{u8(222), u8(10)};
    let text = Array<u8,6>{u8(68), u8(69), u8(58), u8(48), u8(65), u8(0)};
    loan_read(none) { |a| loan_read(blank) { |b| check(array_span(a), array_span(b)) } };
    loan_read(raw) { |a| loan_read(text) { |b| check(array_span(a), array_span(b)) } };
    unit
}
