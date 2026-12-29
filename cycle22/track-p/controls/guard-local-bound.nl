fn largest() -> usize { usize(1000000) }
fn top(a: usize, b: usize) -> usize {
    let bound = largest();
    if (a > bound || b > bound) { return usize(0); } else { };
    a + b
}
fn main() -> unit {
    let both = top(usize(500000), usize(600000));
    let first = top(usize(1000001), usize(2));
    let second = top(usize(5), usize(1000001));
    assert(both == usize(1100000));
    assert(first == usize(0));
    assert(second == usize(0));
    unit
}
