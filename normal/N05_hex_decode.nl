sum Decoded { Bytes(HeapArray<u8>), OddLength, BadDigit(usize), NoMemory, }
fn digit(c: u8) -> Option<u8> {
    if (c >= u8(48) && c <= u8(57)) { return Option<u8>::Some(c - u8(48)); } else { unit };
    if (c >= u8(97) && c <= u8(102)) { return Option<u8>::Some(c - u8(87)); } else { unit };
    Option<u8>::None
}
fn pair(a: u8, b: u8) -> Option<u8> {
    let hi = match digit(a) {
        None => { return Option<u8>::None; },
        Some(v) => { v },
    };
    let lo = match digit(b) {
        None => { return Option<u8>::None; },
        Some(v) => { v },
    };
    if (hi < u8(16) && lo < u8(16)) {
        let top = hi * u8(16);
        Option<u8>::Some(top + lo)
    } else { Option<u8>::None }
}
fn decode(s: span<read,u8>) -> Decoded {
    let n = len(s);
    let odd = n % usize(2);
    if (odd == usize(1)) { return Decoded::OddLength; } else { unit };
    match try_heap_array<u8>(n / usize(2)) {
        None => { return Decoded::NoMemory; },
        Some(d) => {
            loop (i = usize(0), k = usize(0)) {
                if (i < n) {
                    let j = i + usize(1);
                    if (j < n) {
                        match pair(read(element(s, i)), read(element(s, j))) {
                            None => {
                                release_heap(d);
                                return Decoded::BadDigit(i);
                            },
                            Some(v) => {
                                let kept = loan_write(d) { |w|
                                    let out = array_span(w);
                                    if (k < len(out)) {
                                        store(element(out, k), v);
                                        true
                                    } else { false }
                                };
                                if (kept && k < n) { continue(j + usize(1), k + usize(1)); } else {
                                    release_heap(d);
                                    return Decoded::BadDigit(n);
                                }
                            },
                        }
                    } else {
                        release_heap(d);
                        return Decoded::OddLength;
                    }
                } else { return Decoded::Bytes(d); }
            }
        },
    }
}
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
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match decode(s) {
        OddLength => { usize(70001) },
        NoMemory => { usize(4242) },
        BadDigit(at) => { add_cap(usize(80000), at) },
        Bytes(d) => { finish(d) },
    }
}
