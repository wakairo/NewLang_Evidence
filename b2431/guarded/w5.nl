fn wire(p: usize) -> usize {
    if (p < usize(10)) { let q = p + usize(1); q } else { p }
}
fn main() -> unit {
    let key = usize(1);
    let input = if (key < usize(2)) { usize(5) } else { usize(6) };
    let size = wire(input);
    assert(size == usize(6)); let queue = if (size < usize(8)) { usize(7) } else { usize(9) };
    unit
}
