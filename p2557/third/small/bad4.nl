fn at(s: span<read,u8>, w: usize, h: usize, x: usize, y: usize) -> u8 {
    if (w > usize(4096) || h > usize(4096)) { return u8(0); } else { unit };
    if (len(s) < { h * w }) { return u8(0); } else { unit };
    if (x > w || y >= h) { return u8(0); } else { unit };
    read(element(s, { y * w } + x))
}
fn main() -> unit { unit }
