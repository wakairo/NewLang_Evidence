// 63 parts of the input as local names
fn use(name: span<read,u8>, value: span<read,u8>) -> usize { if (len(name) > len(value)) { usize(1) } else { usize(0) } }
fn f(b: span<read,u8>, colon: usize) -> usize {
    if (colon >= len(b)) { return usize(0); } else { unit };
    let name = subspan(b, usize(0), colon);
    let value = subspan(b, colon, len(b) - colon);
    use(name, value)
}
fn main() -> unit { unit }
