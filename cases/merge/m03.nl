fn choose(a: HeapArray<u32>, b: HeapArray<u32>, first: bool) -> HeapArray<u32> {
    if (first) {
        release_heap(b);
        a
    } else {
        release_heap(a);
        b
    }
}
fn size_and_end(d: HeapArray<u32>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
fn run(first: bool) -> usize {
    let a = match try_heap_array<u32>(usize(3)) { Some(v) => { v }, None => { return usize(0); } };
    let b = match try_heap_array<u32>(usize(8)) {
        Some(v) => { v },
        None => { release_heap(a); return usize(0); },
    };
    size_and_end(choose(a, b, first))
}
fn main() -> unit {
    let x = run(true);
    assert(x == usize(3));
    let y = run(false);
    assert(y == usize(8));
}
