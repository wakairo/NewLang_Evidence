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
fn push(v: Vec, x: u32) -> Option<Vec> {
    let n = v@count;
    let cap = loan_read(v@data) { |r| len(array_span(r)) };
    let room = if (n < cap) { Option<Vec>::Some(v) } else { grown(v) };
    match room {
        None => { Option<Vec>::None },
        Some(w) => {
            let Vec { data, count } = w;
            let done = loan_write(data) { |z| put(array_span(z), count, x) };
            if (done && count < usize(2000000)) { Option<Vec>::Some(Vec { data: data, count: count + usize(1) }) }
            else { release_heap(data); Option<Vec>::None }
        },
    }
}
fn all(v0: Vec, n: usize) -> Option<Vec> {
    loop (i = usize(0), v = v0) {
        if (i < n) {
            match push(v, number(i)) {
                None => { return Option<Vec>::None; },
                Some(w) => { continue(i + usize(1), w); },
            }
        } else { return Option<Vec>::Some(v); }
    }
}
export(c) fn fill(n: usize) -> u64 {
    match try_heap_array<u32>(usize(2)) { None => { u64(18446744073709551615) }, Some(d) => {
        match all(Vec { data: d, count: usize(0) }, n) { None => { u64(18446744073709551615) }, Some(v) => { finish(v) }, }
    }, }
}
