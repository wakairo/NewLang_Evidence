struct Counts { length: usize }
fn main() -> unit {
    let x = Counts{length: usize(2)};
    let n = x.length;
    assert(n == usize(2));
}
