struct Link { is_target: bool }
fn is_target(s: span<read,u8>, at: usize, n: usize) -> bool {
    if (n != usize(6)) { return false; } else { unit };
    if (at > len(s)) { return false; } else { unit };
    let left = len(s) - at;
    if (n > left) { return false; } else { unit };
    let t = subspan(s, at, n);
    if (read(element(t, usize(0))) != u8(116)) { return false; } else { unit };
    if (read(element(t, usize(1))) != u8(97)) { return false; } else { unit };
    if (read(element(t, usize(2))) != u8(114)) { return false; } else { unit };
    if (read(element(t, usize(3))) != u8(103)) { return false; } else { unit };
    if (read(element(t, usize(4))) != u8(101)) { return false; } else { unit };
    read(element(t, usize(5))) == u8(116)
}
fn finish(buf: HeapArray<u8>, failed: bool, at: usize, n: usize, out: ref<write,Link>) -> Option<HeapArray<u8>> {
    if (failed) { release_heap(buf) } else { unit };
    let t = loan_read(buf) { |r| is_target(array_span(r), at, n) };
    store(out@is_target, t);
    if (failed) { Option<HeapArray<u8>>::None } else { Option<HeapArray<u8>>::Some(buf) }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(b) => {
            let l = Link { is_target: false };
            let r = loan_write(l) { |w| finish(b, false, usize(0), usize(6), w) };
            match r { None => { unit }, Some(k) => { release_heap(k) }, }
        },
    }
}
