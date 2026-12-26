fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
fn tag(n: usize) -> usize {
    if (n < usize(1000)) { n + usize(1000) } else { n }
}
struct Unsent { data: HeapArray<u8>, code: i32 }
fn send(d: HeapArray<u8>, ready: bool) -> Option<Unsent> {
    if (ready) {
        release_heap(d);
        return Option<Unsent>::None;
    } else { };
    Option<Unsent>::Some(Unsent { code: i32(11), data: d })
}
fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    match send(d, ready) {
        None => { n },
        Some(u) => {
            let Unsent { data: back, code } = u;
            tag(size_of(back))
        },
    }
}
export(c) fn go(n: usize, ready: bool) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { settle(d, ready) },
    }
}
