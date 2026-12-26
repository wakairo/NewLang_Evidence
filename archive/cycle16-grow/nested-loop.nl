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
fn grown(v: Vec) -> Option<Vec> {
    let Vec { data, count } = v;
    let old = loan_read(data) { |r| len(array_span(r)) };
    if (old <= usize(1000000)) {
        match try_heap_array<u32>(old * usize(2)) {
            None => { release_heap(data); Option<Vec>::None },
            Some(d) => {
                loan_write(d) { |w| loan_read(data) { |r| copy_front(array_span(w), array_span(r)) } };
                release_heap(data);
                Option<Vec>::Some(Vec { data: d, count: count })
            },
        }
    } else { release_heap(data); Option<Vec>::None }
}
fn all(v0: Vec, n: usize) -> Option<Vec> {
    loop (v = v0) {
        let more = loan_write(v) { |w|
            loop (i = read(w@count)) {
                if (i < n) { if (put(array_span(w@data), i, number(i))) { continue(i + usize(1)); } else { store(w@count, i); break true; } }
                else { store(w@count, i); break false; }
            }
        };
        if (more) {
            match grown(v) { None => { return Option<Vec>::None; }, Some(w) => { continue(w); }, }
        } else { return Option<Vec>::Some(v); }
    }
}
export(c) fn fill(n: usize) -> u64 {
    match try_heap_array<u32>(usize(2)) { None => { u64(18446744073709551615) }, Some(d) => {
        match all(Vec { data: d, count: usize(0) }, n) { None => { u64(18446744073709551615) }, Some(v) => { finish(v) }, }
    }, }
}
