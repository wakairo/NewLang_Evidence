struct Vec { data: HeapArray<u8>, used: usize }
fn put_at(d: span<write,u8>, i: usize, x: u8) -> unit { if (i < len(d)) { store(element(d, i), x) } else { unit } }
fn copy_front(to: span<write,u8>, from: span<read,u8>) -> unit {
    if (len(from) <= len(to)) { copy_elements(subspan(to, usize(0), len(from)), from) } else { unit }
}
fn twice(n: usize) -> usize {
    if (n == usize(0)) { usize(4) } else { if (n <= usize(1000000000)) { n * usize(2) } else { n } }
}
fn grow(v: ref<write,Vec>) -> bool {
    match try_heap_array<u8>(twice(len(array_span(v@data)))) {
        None => { false },
        Some(big) => {
            loan_write(big) { |w| copy_front(array_span(w), array_span(v@data)) };
            release_heap(replace(v@data, big));
            true
        },
    }
}
fn push(v: ref<write,Vec>, x: u8) -> bool {
    let used = read(v@used);
    let room = if (used < len(array_span(v@data))) { true } else { grow(v) };
    if (room && used < len(array_span(v@data))) {
        put_at(array_span(v@data), used, x);
        store(v@used, used + usize(1));
        true
    } else { false }
}
fn collect(s: span<read,u8>, v: ref<write,Vec>) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (push(v, read(element(s, i)))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}
fn main() -> unit { unit }
