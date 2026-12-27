fn set(s: span<write,i32>, i: usize, x: i32) -> unit {
    if (i < len(s)) { store(element(s, i), x) } else { unit }
}
fn route(d: HeapArray<i32>, a: Option<i32>, b: bool) -> HeapArray<i32> {
    match a {
        Some(x) => {
            if (x < i32(0)) {
                if (b) { loan_write(d) { |w| set(array_span(w), usize(0), x) }; d } else { d }
            } else {
                loan_write(d) { |w| set(array_span(w), usize(1), x) };
                d
            }
        },
        None => {
            if (b) { d } else { loan_write(d) { |w| set(array_span(w), usize(2), i32(-7)) }; d }
        },
    }
}
fn code(d: HeapArray<i32>) -> i32 {
    let c = loan_read(d) { |r|
        let s = array_span(r);
        if (len(s) == usize(3)) {
            if (read(element(s, usize(0))) != i32(0)) { read(element(s, usize(0))) } else {
                if (read(element(s, usize(1))) != i32(0)) { read(element(s, usize(1))) } else { read(element(s, usize(2))) }
            }
        } else { i32(99) }
    };
    release_heap(d);
    c
}
fn run(a: Option<i32>, b: bool) -> i32 {
    match try_heap_array<i32>(usize(3)) {
        Some(d) => { code(route(d, a, b)) },
        None => { i32(98) },
    }
}
fn main() -> unit {
    let p = run(Option<i32>::Some(i32(-4)), true);
    assert(p == i32(-4));
    let q = run(Option<i32>::Some(i32(-4)), false);
    assert(q == i32(0));
    let r = run(Option<i32>::Some(i32(12)), false);
    assert(r == i32(12));
    let s = run(Option<i32>::None, false);
    assert(s == i32(-7));
    let t = run(Option<i32>::None, true);
    assert(t == i32(0));
}
