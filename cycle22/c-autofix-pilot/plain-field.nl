struct Counts { value: usize }
fn main() -> unit {
    let x = Counts{value: usize(2)};
    let n = x.value;
    assert(n == usize(2));
}
