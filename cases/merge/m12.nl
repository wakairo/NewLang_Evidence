struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
fn order(a: HeapArray<u8>, b: HeapArray<u8>) -> Two {
    let na = loan_read(a) { |r| len(array_span(r)) };
    let nb = loan_read(b) { |r| len(array_span(r)) };
    if (na <= nb) { Two { left: a, right: b } } else { Two { left: b, right: a } }
}
fn measure(t: Two) -> usize {
    let n = loan_read(t) { |r|
        let x = len(array_span(r@left));
        let y = len(array_span(r@right));
        if (x < usize(10)) { if (y < usize(10)) { let tens = x * usize(10); tens + y } else { usize(0) } } else { usize(0) }
    };
    let Two { left, right } = t;
    release_heap(right);
    release_heap(left);
    n
}
fn run(p: usize, q: usize) -> usize {
    match try_heap_array<u8>(p) {
        None => { usize(1) },
        Some(a) => {
            match try_heap_array<u8>(q) {
                None => { release_heap(a); usize(2) },
                Some(b) => { measure(order(a, b)) },
            }
        },
    }
}
fn main() -> unit {
    let a = run(usize(7), usize(3));
    assert(a == usize(37));
    let b = run(usize(3), usize(7));
    assert(b == usize(37));
}
