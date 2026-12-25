fn nibble(c: u8) -> u8 {
    if (c < u8(48)) { return u8(255); } else { };
    if (c <= u8(57)) { return c - u8(48); } else { };
    if (c < u8(65)) { return u8(255); } else { };
    if (c <= u8(70)) { return c - u8(55); } else { };
    u8(255)
}

fn decode(d: span<write,u8>, s: span<read,u8>) -> bool {
    loop (i = usize(0), j = usize(0)) {
        if (j < len(s)) {
            let k = j + usize(1);
            if (k < len(s)) {
                let hi = nibble(read(element(s, j)));
                let lo = nibble(read(element(s, k)));
                if (hi < u8(16)) {
                    if (lo < u8(16)) {
                        if (i < len(d)) {
                            let top = hi * u8(16);
                            store(element(d, i), top + lo);
                            continue(i + usize(1), k + usize(1));
                        } else { return false; }
                    } else { return false; }
                } else { return false; }
            } else { return false; }
        } else { return true; }
    }
}

fn from_hex(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s) / usize(2)) {
        None => { Option<HeapArray<u8>>::None },
        Some(out) => {
            let good = loan_write(out) { |w| decode(array_span(w), s) };
            if (good) { } else { release_heap(out); return Option<HeapArray<u8>>::None; };
            Option<HeapArray<u8>>::Some(out)
        },
    }
}

fn main() -> unit {
    let text = Array<u8,4>{u8(65), u8(48), u8(71), u8(48)};
    loan_read(text) { |r|
        match from_hex(array_span(r)) {
            None => { unit },
            Some(out) => { release_heap(out) },
        }
    };
    unit
}
