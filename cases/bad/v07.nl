struct Text { data: HeapArray<u8>, used: usize, other: usize }
fn update(p: ref<write,usize>, q: ref<write,usize>, s: span<read,u8>) -> u8 {
    if (read(p) < len(s)) {
        store(q, usize(50));
        read(element(s, read(p)))
    } else { u8(7) }
}
fn run(t: ref<write,Text>, same: bool) -> u8 {
    let s = array_span(t@data);
    if (same) { update(t@used, t@used, s) } else { update(t@used, t@other, s) }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => {
            let t = Text { data: b, used: usize(1), other: usize(0) };
            let x = loan_write(t) { |w| run(w, false) };
            let y = loan_write(t) { |w| run(w, true) };
            let Text { data, used, other } = t;
            release_heap(data)
        },
    }
}
