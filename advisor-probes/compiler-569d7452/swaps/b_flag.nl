fn step(src: span<read,u8>, dst: span<write,u8>) -> unit {
    let n = if (len(src) < len(dst)) { len(src) } else { len(dst) };
    loop (i = usize(0)) {
        if (i < n) {
            let v = read(element(src, i));
            store(element(dst, i), v);
            continue(i + usize(1));
        } else { break unit; };
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => {
        match try_heap_array<u8>(usize(4)) { None => { release_heap(a) }, Some(b) => {
            let r = loop (even = true, i = u8(0)) {
                if (i < u8(4)) {
                    if (even) { loan_read(a) { |s| loan_write(b) { |d| step(array_span(s), array_span(d)) } } }
                    else { loan_read(b) { |s| loan_write(a) { |d| step(array_span(s), array_span(d)) } } };
                    continue(!even, i + u8(1));
                } else { break i; };
            };
            release_heap(a); release_heap(b)
        }, }
    }, }
}
