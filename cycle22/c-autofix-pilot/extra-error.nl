struct Counts { value: usize }
fn main() -> unit {
    let x = Counts{value: usize(2)};
    let n = x.value;
    let unrelated = missing_name;
    assert(n == usize(2));
}
