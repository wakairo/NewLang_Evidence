struct Counts { len: usize }
fn main() -> unit {
    let x = Counts{len: usize(2)};
    let n = x@len;
    assert(n == usize(2));
}
