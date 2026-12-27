// 61 the same with the input and two places, no spare branch
fn trimmed(b: span<read,u8>, start: usize, end: usize) -> usize {
    loop (n = end) {
        if (n <= start) { return n; } else { unit };
        if (read(element(b, n - usize(1))) == u8(32)) { continue(n - usize(1)); } else { return n; }
    }
}
fn main() -> unit { unit }
