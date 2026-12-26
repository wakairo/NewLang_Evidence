fn sum8(s: span<read,u8>) -> u32 {
    loop (i = usize(0), acc = u32(0)) {
        if (i < len(s)) {
            let x = u32(read(element(s, i)));
            if (acc < u32(4000000000)) { continue(i + usize(1), acc + x); } else { return acc; }
        } else { return acc; }
    }
}
fn fill(s: span<write,u8>, k: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) { store(element(s, i), k); continue(i + usize(1)); } else { return unit; }
    }
}
struct Buf { data: HeapArray<u8>, used: usize }
fn paint(b: ref<write,Buf>, k: u8) -> unit { fill(array_span(b@data), k) }
fn total(b: ref<read,Buf>) -> u32 { sum8(array_span(b@data)) }
export(c) fn go(n: usize, k: u8) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(4294967295) },
        Some(d) => {
            let b = Buf { data: d, used: usize(0) };
            loan_write(b) { |w| paint(w, k) };
            let t = loan_read(b) { |r| total(r) };
            let Buf { data, used } = b;
            release_heap(data);
            t
        },
    }
}
