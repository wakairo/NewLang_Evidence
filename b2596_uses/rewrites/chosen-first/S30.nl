fn resize(list: ref<write,List>, size: usize) -> bool {
    let used = read(list@used);
    if (used > size || used > len(array_span(list@data))) { return false; } else { };
    let fresh = match try_heap_array<u32>(size) { None => { return false; }, Some(x) => { x }, };
    loan_write(fresh) { |w|
        let to = array_span(w);
        let from = array_span(list@data);
        loop (i = usize(0)) {
            if (i < used && i < len(to) && i < len(from)) {
                store(element(to, i), read(element(from, i)));
                continue(i + usize(1));
            } else { break unit; }
        }
    };
    let old = replace(list@data, fresh);
    release_heap(old);
    true
}
