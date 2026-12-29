fn origin() -> usize {
    usize(2)
}

fn increment() -> usize {
    let n = origin();
    n + usize(1)
}

fn main() -> unit {
    let answer = increment();
    assert(answer == usize(3));
}
