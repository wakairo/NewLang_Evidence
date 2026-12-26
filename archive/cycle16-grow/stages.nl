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
fn some(w: ref<write,Vec>, n: usize) -> bool {
    let to = array_span(w@data);
    let last = loop (i = read(w@count)) {
        if (i < n) { if (put(to, i, number(i))) { continue(i + usize(1)); } else { break i; } } else { break i; }
    };
    store(w@count, last);
    last < n
}
fn stage(v: Vec, n: usize) -> Option<Vec> {
    let more = loan_write(v) { |w| some(w, n) };
    if (more) { grown(v) } else { Option<Vec>::Some(v) }
}
fn whole(v: Vec, n: usize) -> Option<Vec> {
    if (v@count == n) { Option<Vec>::Some(v) } else {
        let Vec { data, count } = v;
        release_heap(data);
        Option<Vec>::None
    }
}
fn all(v0: Vec, n: usize) -> Option<Vec> {
    match stage(v0, n) { None => { Option<Vec>::None }, Some(v1) => {
    match stage(v1, n) { None => { Option<Vec>::None }, Some(v2) => {
    match stage(v2, n) { None => { Option<Vec>::None }, Some(v3) => {
    match stage(v3, n) { None => { Option<Vec>::None }, Some(v4) => {
    match stage(v4, n) { None => { Option<Vec>::None }, Some(v5) => {
    match stage(v5, n) { None => { Option<Vec>::None }, Some(v6) => {
    match stage(v6, n) { None => { Option<Vec>::None }, Some(v7) => {
    match stage(v7, n) { None => { Option<Vec>::None }, Some(v8) => {
    match stage(v8, n) { None => { Option<Vec>::None }, Some(v9) => {
    match stage(v9, n) { None => { Option<Vec>::None }, Some(v10) => {
    match stage(v10, n) { None => { Option<Vec>::None }, Some(v11) => {
    match stage(v11, n) { None => { Option<Vec>::None }, Some(v12) => {
    match stage(v12, n) { None => { Option<Vec>::None }, Some(v13) => {
    match stage(v13, n) { None => { Option<Vec>::None }, Some(v14) => {
    match stage(v14, n) { None => { Option<Vec>::None }, Some(v15) => {
    match stage(v15, n) { None => { Option<Vec>::None }, Some(v16) => {
    match stage(v16, n) { None => { Option<Vec>::None }, Some(v17) => {
    match stage(v17, n) { None => { Option<Vec>::None }, Some(v18) => {
    match stage(v18, n) { None => { Option<Vec>::None }, Some(v19) => {
    whole(v19, n)
    }, }}, }}, }}, }}, }}, }}, }}, }}, }}, }}, }}, }}, }}, }}, }}, }}, }}, }}, }
}
export(c) fn fill(n: usize) -> u64 {
    match try_heap_array<u32>(usize(2)) { None => { u64(18446744073709551615) }, Some(d) => {
        match all(Vec { data: d, count: usize(0) }, n) { None => { u64(18446744073709551615) }, Some(v) => { finish(v) }, }
    }, }
}
