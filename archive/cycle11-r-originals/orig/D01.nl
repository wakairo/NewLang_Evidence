fn bounded_length(s: span<read,u8>, n: usize) -> usize {
    loop (i = usize(0)) {
        if (i < n) {
            if (i < len(s)) {
                if (read(element(s, i)) == u8(0)) { break i; } else { continue(i + usize(1)); }
            } else { break i; }
        } else { break i; }
    }
}

fn copy_common(dst: span<write,u8>, src: span<read,u8>) -> usize {
    loop (i = usize(0)) {
        if (i < len(src)) {
            if (i < len(dst)) {
                store(element(dst, i), read(element(src, i)));
                continue(i + usize(1));
            } else { break i; }
        } else { break i; }
    }
}

fn duplicate(s: span<read,u8>, n: usize) -> Option<HeapArray<u8>> {
    let k = bounded_length(s, n);
    if (k < usize(18446744073709551615)) {
        match try_heap_array<u8>(k + usize(1)) {
            None => { Option<HeapArray<u8>>::None },
            Some(text) => {
                loan_write(text) { |w|
                    let d = array_span(w);
                    if (k <= len(s)) { copy_common(d, subspan(s, usize(0), k)); } else { };
                    if (k < len(d)) { store(element(d, k), u8(0)); } else { };
                };
                Option<HeapArray<u8>>::Some(text)
            },
        }
    } else { Option<HeapArray<u8>>::None }
}

fn at(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(255) }
}

fn check(s: span<read,u8>, n: usize, size: usize, head: u8, last: u8) -> unit {
    match duplicate(s, n) {
        None => { unit },
        Some(text) => {
            let z = loan_read(text) { |r| len(array_span(r)) };
            let h = loan_read(text) { |r| at(array_span(r), usize(0)) };
            let t = loan_read(text) { |r|
                let d = array_span(r);
                if (len(d) > usize(1)) { at(d, len(d) - usize(2)) } else { u8(0) }
            };
            let e = loan_read(text) { |r|
                let d = array_span(r);
                if (len(d) > usize(0)) { at(d, len(d) - usize(1)) } else { u8(1) }
            };
            release_heap(text);
            assert(z == size);
            assert(h == head);
            assert(t == last);
            assert(e == u8(0));
            unit
        },
    }
}

fn main() -> unit {
    let word = Array<u8,6>{u8(112), u8(97), u8(110), u8(107), u8(0), u8(33)};
    let bare = Array<u8,2>{u8(111), u8(107)};
    loan_read(word) { |r|
        let s = array_span(r);
        check(s, usize(10), usize(5), u8(112), u8(107));
        check(s, usize(2), usize(3), u8(112), u8(97));
        check(s, usize(0), usize(1), u8(0), u8(0));
    };
    loan_read(bare) { |r| check(array_span(r), usize(9), usize(3), u8(111), u8(107)) };
    unit
}
