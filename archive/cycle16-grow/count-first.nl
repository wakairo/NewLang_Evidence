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
fn some(w: ref<write,Vec>, n: usize) -> bool {
    let to = array_span(w@data);
    let last = loop (i = read(w@count)) {
        if (i < n) { if (put(to, i, number(i))) { continue(i + usize(1)); } else { break i; } } else { break i; }
    };
    store(w@count, last);
    last < n
}
export(c) fn fill(n: usize) -> u64 {
    match try_heap_array<u32>(n) { None => { u64(18446744073709551615) }, Some(d) => {
        let v = Vec { data: d, count: usize(0) };
        let more = loan_write(v) { |w| some(w, n) };
        finish(v)
    }, }
}
