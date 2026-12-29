struct Pile { data: HeapArray<u8>, used: usize }
fn grow(p: ref<write,Pile>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => { release_heap(replace(p@data, big)); store(p@used, usize(0)); true },
    }
}
fn outer(p: ref<write,Pile>, n: usize) -> bool { grow(p, n) }
fn size(p: ref<read,Pile>) -> usize { let s = array_span(p@data); len(s) }
fn two(p: ref<write,Pile>, q: ref<write,Pile>, n: usize) -> bool { let a = grow(p, n); let b = grow(q, n); a && b }

unchecked extern(c) fn measured_length(s: span<read,u8>) -> u8;
export(c) fn exercise() -> u8 {
    match try_heap_array<u8>(usize(8)) {
        None => { u8(255) },
        Some(first) => {
            let q = Pile { data: first, used: usize(7) };
            let changed = loan_write(q) { |p| outer(p, usize(1)) };
            let got = loan_read(q) { |p| measured_length(array_span(p@data)) };
            let Pile { data, used } = q;
            release_heap(data);
            got
        },
    }
}
