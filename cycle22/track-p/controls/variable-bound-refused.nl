fn limit(small: bool) -> usize {
    if (small) { usize(1000000) } else { usize(18446744073709551615) }
}
fn sum_under_limit(a: usize, b: usize, small: bool) -> usize {
    if (a > limit(small) || b > limit(small)) { return usize(0); } else { unit };
    a + b
}
fn main() -> unit { unit }
