struct Text { bytes: HeapArray<u8>, used: usize, sum: m32 }
fn mix(sum: ref<write,m32>, x: u8) -> unit {
    let up = read(sum) * m32(31);
    store(sum, up + m32(x))
}
fn extend(t: ref<write,Text>, from: span<read,u8>) -> bool {
    let out = array_span(t@bytes);
    if (read(t@used) <= len(out)) {
        let room = len(out) - read(t@used);
        if (len(from) <= room) {
            loop (i = usize(0)) {
                if (i < len(from)) { mix(t@sum, read(element(from, i))); continue(i + usize(1)); } else { break unit; }
            };
            copy_elements(subspan(out, read(t@used), len(from)), from);
            store(t@used, read(t@used) + len(from));
            true
        } else { false }
    } else { false }
}
fn run(n: usize) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(1) },
        Some(b) => {
            let t = Text { bytes: b, used: usize(0), sum: m32(0) };
            let word = Array<u8,2>{u8(3), u8(4)};
            let ok = loan_read(word) { |r| loan_write(t) { |w| extend(w, array_span(r)) && extend(w, array_span(r)) } };
            let Text { bytes, used, sum } = t;
            release_heap(bytes);
            if (ok) { u32(sum) } else { u32(used) }
        },
    }
}
fn main() -> unit {
    let a = run(usize(4));
    assert(a == u32(93314));
    let b = run(usize(3));
    assert(b == u32(2));
}
