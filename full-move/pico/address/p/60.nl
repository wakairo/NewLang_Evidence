// 60 trim the end of a span that is the text itself, no spare branch
fn trimmed(s: span<read,u8>) -> usize {
    loop (n = len(s)) {
        if (n == usize(0)) { return n; } else { unit };
        if (read(element(s, n - usize(1))) == u8(32)) { continue(n - usize(1)); } else { return n; }
    }
}
fn main() -> unit { unit }
