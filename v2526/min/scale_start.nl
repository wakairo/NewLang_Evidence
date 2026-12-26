fn at(h: ref<read,Array<u32,64>>, start: usize, m: usize) -> u32 {
    let s = array_span(h);
    if (m >= usize(64)) { return u32(0); } else { unit };
    if (start > m) { return u32(0); } else { unit };
    loop (k = start) {
        let v = read(element(s, k));
        let j = k * usize(2);
        if (j <= m) { continue(j); } else { return v; }
    }
}
fn main() -> unit { unit }
