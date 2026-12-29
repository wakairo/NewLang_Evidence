struct Text { data: HeapArray<u8>, used: usize }

fn push(t: ref<write,Text>, code: u8) -> bool {
    let out = array_span(t@data);
    let used = read(t@used);
    if (used < len(out)) {
        store(element(out, used), code);
        store(t@used, used + usize(1));
        true
    } else { false }
}

fn grow(t: ref<write,Text>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => {
            let fits = loan_write(big) { |w|
                let to = array_span(w);
                let from = array_span(t@data);
                if (len(from) <= len(to)) {
                    copy_elements(subspan(to, usize(0), len(from)), from);
                    true
                } else { false }
            };
            if (fits) {
                release_heap(replace(t@data, big));
                true
            } else {
                release_heap(big);
                false
            }
        },
    }
}

fn append(t: ref<write,Text>, code: u8) -> bool {
    if (push(t, code)) { return true; } else {};
    if (grow(t, usize(4))) { push(t, code) } else { false }
}

fn fill(t: ref<write,Text>) -> usize {
    loop (i = usize(0)) {
        if (i >= usize(3)) { break i; } else {};
        let code = if (i == usize(0)) { u8(65) } else {
            if (i == usize(1)) { u8(66) } else { u8(67) }
        };
        if (append(t, code)) { continue(i + usize(1)); } else { break i; }
    }
}

fn oracle(t: ref<read,Text>, n: usize) -> u8 {
    let data = array_span(t@data);
    let stored = read(t@used);
    let capacity = len(data);
    assert(n == stored);
    assert(n == usize(1) || n == usize(3));
    assert(capacity >= n);
    let p0 = read(element(data, usize(0)));
    assert(p0 == u8(65));
    if (n == usize(3)) {
        let p1 = read(element(data, usize(1)));
        assert(p1 == u8(66));
        let p2 = read(element(data, usize(2)));
        assert(p2 == u8(67));
        u8(3)
    } else { u8(1) }
}

export(c) fn append_three() -> u8 {
    match try_heap_array<u8>(usize(1)) {
        None => { u8(0) },
        Some(initial) => {
            let t = Text { data: initial, used: usize(0) };
            let added = loan_write(t) { |w| fill(w) };
            let answer = loan_read(t) { |r| oracle(r, added) };
            let Text { data, used } = t;
            release_heap(data);
            answer
        },
    }
}
