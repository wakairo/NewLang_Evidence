fn f(n: usize, m: usize) -> usize {
    loop (i = usize(0)) {
        if (i < n) {
            loop (j = usize(0)) { if (j < m) { continue(j + usize(1)); } else { break unit; } };
            continue(i + usize(1));
        } else { return i; }
    }
}
fn main() -> unit { unit }
