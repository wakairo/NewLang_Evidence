struct Text { data: HeapArray<u8>, touched: usize }

fn clear(t: ref<write,Text>) -> bool {
    match try_heap_array<u8>(usize(0)) {
        None => { false },
        Some(next) => {
            release_heap(replace(t@data, next));
            true
        },
    }
}

fn clear_and_note(t: ref<write,Text>) -> bool {
    let cleared = clear(t);
    if (cleared) { store(t@touched, usize(1)) } else { };
    cleared
}

fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { assert(false) },
        Some(data) => {
            let text = Text { data: data, touched: usize(0) };
            let before = loan_read(text) { |r| len(array_span(r@data)) };
            let cleared = loan_write(text) { |w| clear_and_note(w) };
            let after = loan_read(text) { |r| len(array_span(r@data)) };
            let Text { data: retained, touched } = text;
            release_heap(retained);
            assert(before == usize(2));
            assert(cleared && after == usize(0) && touched == usize(1));
        },
    }
}
