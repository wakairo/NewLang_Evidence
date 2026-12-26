struct Vec { data: HeapArray<u32>, count: usize }
fn copy_front(to: span<write,u32>, from: span<read,u32>) -> unit {
    let n = len(from);
    if (n <= len(to)) { copy_elements(subspan(to, usize(0), n), from) } else { unit }
}
fn put(to: span<write,u32>, i: usize, x: u32) -> bool {
    if (i < len(to)) { store(element(to, i), x); true } else { false }
}
fn total(s: span<read,u32>, n: usize) -> u64 {
    loop (i = usize(0), acc = u64(0)) {
        if (i < n && i < len(s)) {
            if (acc < u64(1000000000000)) {
                let x = read(element(s, i));
                continue(i + usize(1), acc + u64(x));
            } else { break acc; }
        } else { break acc; }
    }
}
fn number(i: usize) -> u32 { if (i < usize(1000000)) { u32(i) } else { u32(1) } }
fn finish(v: Vec) -> u64 {
    let Vec { data, count } = v;
    let t = loan_read(data) { |r| total(array_span(r), count) };
    release_heap(data);
    t
}
fn push_in(v: ref<write,Vec>, x: u32) -> bool {
    let n = read(v@count);
    let cap = len(array_span(v@data));
    let room = if (n < cap) { true } else {
        if (cap <= usize(1000000)) {
            match try_heap_array<u32>(cap * usize(2)) {
                None => { false },
                Some(d) => {
                    loan_write(d) { |w| copy_front(array_span(w), array_span(v@data)) };
                    let old = replace(v@data, d);
                    release_heap(old);
                    true
                },
            }
        } else { false }
    };
    if (room && n < usize(2000000)) {
        store(v@count, n + usize(1));
        put(array_span(v@data), n, x)
    } else { false }
}
export(c) fn fill(n: usize) -> u64 {
    match try_heap_array<u32>(usize(2)) { None => { u64(18446744073709551615) }, Some(d) => {
        let v = Vec { data: d, count: usize(0) };
        let ok = loan_write(v) { |w|
            loop (i = usize(0)) {
                if (i < n) { if (push_in(w, number(i))) { continue(i + usize(1)); } else { break false; } } else { break true; }
            }
        };
        let t = finish(v);
        if (ok) { t } else { u64(18446744073709551615) }
    }, }
}
