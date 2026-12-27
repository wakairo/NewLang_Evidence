struct Mix { keys: HeapArray<u32>, vals: HeapArray<u32>, base: u32 }
fn scale(m: ref<write,Mix>, i: usize) -> u32 {
    let k = array_span(m@keys);
    let v = array_span(m@vals);
    if (i < len(k)) {
        if (i < len(v)) {
            if (read(element(k, i)) != u32(0)) {
                store(element(v, i), u32(900));
                store(m@base, u32(1));
                read(element(v, i)) / read(element(k, i))
            } else { u32(1000) }
        } else { u32(1001) }
    } else { u32(1002) }
}
fn run(key: u32, i: usize) -> u32 {
    let k = match try_heap_array<u32>(usize(2)) { Some(x) => { x }, None => { return u32(1); } };
    let v = match try_heap_array<u32>(usize(2)) { Some(x) => { x }, None => { release_heap(k); return u32(2); } };
    loan_write(k) { |w| store(element(array_span(w), usize(1)), key) };
    let m = Mix { keys: k, vals: v, base: u32(0) };
    let r = loan_write(m) { |w| scale(w, i) };
    let Mix { keys, vals, base } = m;
    release_heap(keys);
    release_heap(vals);
    r
}
fn main() -> unit {
    let a = run(u32(9), usize(1));
    assert(a == u32(100));
    let b = run(u32(9), usize(0));
    assert(b == u32(1000));
    let c = run(u32(9), usize(2));
    assert(c == u32(1002));
}
