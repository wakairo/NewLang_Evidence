fn mid(s: span<read,u8>, lo: usize, hi: usize) -> u8 {
    if (lo >= hi || hi > len(s)) { return u8(0); } else { unit };
    let half = { hi - lo } / usize(2);
    read(element(s, lo + half))
}
fn main() -> unit { unit }
