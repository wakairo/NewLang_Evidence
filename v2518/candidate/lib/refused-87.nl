struct Color { range: u64, text: HeapArray<u8> }
fn copy_text(from: span<read,u8>, to: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(from)) {
            if (i < len(to)) { store(element(to, i), read(element(from, i))); continue(i + usize(1)); } else { return unit; }
        } else { return unit; }
    }
}
fn clone_text(c: ref<read,Color>) -> Option<HeapArray<u8>> {
    let from = array_span(c@text);
    match try_heap_array<u8>(len(from)) {
        None => { Option<HeapArray<u8>>::None },
        Some(fresh) => {
            loan_write(fresh) { |w| copy_text(from, array_span(w)) };
            Option<HeapArray<u8>>::Some(fresh)
        },
    }
}
export(c) fn end_color(c: Color) -> unit { let Color { range, text } = c; release_heap(text) }

