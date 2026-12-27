// 20 spans passed on, down only
fn use(name: span<read,u8>, value: span<read,u8>) -> usize { if (len(name) > len(value)) { usize(1) } else { usize(0) } }
fn line(b: span<read,u8>, colon: usize) -> usize {
    if (colon >= len(b)) { return usize(0); } else { unit };
    use(subspan(b, usize(0), colon), subspan(b, colon, len(b) - colon))
}
fn main() -> unit { unit }
