fn grow(text: ref<write,Text>, size: usize) -> bool {
    if (size < len(array_span(text@data))) { return false; } else { };
    let big = match try_heap_array<u8>(size) { None => { return false; }, Some(x) => { x }, };
    loan_write(big) { |w|
        let to = array_span(w);
        let from = array_span(text@data);
        loop (i = usize(0)) {
            if (i < len(to) && i < len(from)) {
                store(element(to, i), read(element(from, i)));
                continue(i + usize(1));
            } else { break unit; }
        }
    };
    let old = replace(text@data, big);
    release_heap(old);
    true
}
