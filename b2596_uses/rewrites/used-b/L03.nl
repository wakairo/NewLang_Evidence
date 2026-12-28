fn smaller(a: usize, b: usize) -> usize {
    let over = if (a > b) { a - b } else { usize(0) };
    a - over
}
