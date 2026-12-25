fn append_at(to: span<write,u8>, at: usize, from: span<read,u8>) -> bool {
    let n = len(from);
    if (at <= len(to)) {
        let room = len(to) - at;
        if (n <= room) {
            let part = subspan(to, at, n);
            loop (i = usize(0)) {
                if (i < n) { store(element(part, i), read(element(from, i))); continue(i + usize(1)); } else { return true; }
            }
        } else { false }
    } else { false }
}
fn main() -> unit { unit }
