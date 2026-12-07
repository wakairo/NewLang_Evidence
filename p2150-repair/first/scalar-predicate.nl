fn classify(lower: usize, upper: usize) -> bool {
    let comparison = lower < upper;
    comparison
}

fn main() -> unit {
    let first = classify(usize(2), usize(3));
    let second = classify(usize(3), usize(2));
    let kept_first = first;
    let kept_second = second;
    unit
}
