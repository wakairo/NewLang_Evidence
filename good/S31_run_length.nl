fn run_at(bytes: span<read,u8>, start: usize) -> usize {
    if (start >= len(bytes)) { return usize(0); } else { };
    let first = read(element(bytes, start));
    let left = len(bytes) - start;
    loop (count = usize(1)) {
        if (count < left && count < usize(255)) {
            if (read(element(bytes, start + count)) == first) { continue(count + usize(1)); } else { break count; }
        } else { break count; }
    }
}

fn encode(from: span<read,u8>, to: span<write,u8>) -> Option<usize> {
    loop (i = usize(0), out = usize(0)) {
        if (i < len(from)) {
            let count = run_at(from, i);
            assert(count > usize(0) && count <= usize(255) && count <= len(from) - i);
            if (out < len(to) && usize(1) < len(to) - out) {
                store(element(to, out), u8(count));
                store(element(to, out + usize(1)), read(element(from, i)));
                continue(i + count, out + usize(2));
            } else { break Option<usize>::None; }
        } else { break Option<usize>::Some(out); }
    }
}

fn fill(to: span<write,u8>, value: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(to)) { store(element(to, i), value); continue(i + usize(1)); } else { break unit; }
    }
}

fn decode(from: span<read,u8>, to: span<write,u8>) -> Option<usize> {
    if (len(from) % usize(2) != usize(0)) { return Option<usize>::None; } else { };
    loop (i = usize(0), out = usize(0)) {
        if (i < len(from) && usize(1) < len(from) - i) {
            let count = usize(read(element(from, i)));
            let value = read(element(from, i + usize(1)));
            if (out <= len(to) && count <= len(to) - out) {
                fill(subspan(to, out, count), value);
                continue(i + usize(2), out + count);
            } else { break Option<usize>::None; }
        } else { break Option<usize>::Some(out); }
    }
}

fn same(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) { return false; } else { };
    loop (i = usize(0)) {
        if (i < len(a) && i < len(b)) {
            if (read(element(a, i)) == read(element(b, i))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn round_trip(text: span<read,u8>, packed: span<write,u8>, back: span<write,u8>) -> usize {
    match encode(text, packed) {
        None => { usize(1000) },
        Some(size) => {
            if (size > len(packed)) { return usize(1001); } else { };
            match decode(subspan(packed, usize(0), size), back) {
                None => { usize(1002) },
                Some(n) => {
                    if (n <= len(back)) {
                        if (same(subspan(back, usize(0), n), text)) { size } else { usize(1003) }
                    } else { usize(1004) }
                },
            }
        },
    }
}

fn try_text(text: span<read,u8>, room: usize) -> usize {
    match try_heap_array<u8>(room) {
        None => { usize(2000) },
        Some(packed) => {
            match try_heap_array<u8>(len(text)) {
                None => { release_heap(packed); usize(2001) },
                Some(back) => {
                    let size = loan_write(packed) { |p|
                        loan_write(back) { |b| round_trip(text, array_span(p), array_span(b)) }
                    };
                    release_heap(back);
                    release_heap(packed);
                    size
                },
            }
        },
    }
}

fn main() -> unit {
    let text = Array<u8,16>{
        u8(97), u8(97), u8(97), u8(97), u8(97), u8(98), u8(99), u8(99), u8(99), u8(99), u8(99), u8(99), u8(99), u8(99), u8(100), u8(100)
    };
    let good = loan_read(text) { |r| try_text(array_span(r), usize(32)) };
    assert(good == usize(8));
    let tight = loan_read(text) { |r| try_text(array_span(r), usize(7)) };
    assert(tight == usize(1000));
    let odd = Array<u8,3>{u8(2), u8(65), u8(1)};
    let broken = loan_write(text) { |w| loan_read(odd) { |r|
        match decode(array_span(r), array_span(w)) { None => { true }, Some(n) => { false }, }
    } };
    assert(broken);
}
