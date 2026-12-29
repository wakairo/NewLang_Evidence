fn climb(bound: usize) -> usize {
    loop (i = usize(0), tag = usize(7)) {
        if (i < bound) { continue(i + usize(1), tag); } else { break tag; }
    }
}
fn through(bound: usize) -> usize { climb(bound) }
fn main() -> unit {
    let a = through(usize(0));
    let b = through(usize(4));
    assert(a == usize(7));
    assert(b == usize(7));
}
