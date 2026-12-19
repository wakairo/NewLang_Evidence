// USIZE-ADDITION-PRECISION（usize でも同じ）
fn count(n: usize) -> usize {
    loop (i = usize(0)) {
        if (i < n) { continue(i + usize(1)); } else { break i; }
    }
}
