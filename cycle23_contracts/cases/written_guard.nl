struct Text { data: HeapArray<u8>, used: usize }

fn choose(s: span<read,u8>, index: usize) -> Option<usize> {
    if (index < len(s)) {
        Option<usize>::Some(index)
    } else {
        Option<usize>::None
    }
}

fn note(t: ref<write,Text>, index: usize) -> unit {
    store(t@used, index);
}

fn selected(t: ref<write,Text>, requested: usize) -> Option<u8> {
    let s = array_span(t@data);
    let index = choose(s, requested);
    note(t, requested);
    match index {
        None => { Option<u8>::None },
        Some(hit) => {
            if (hit < len(s)) {
                Option<u8>::Some(read(element(s, hit)))
            } else {
                Option<u8>::None
            }
        },
    }
}

fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(data) => {
            let text = Text { data: data, used: usize(0) };
            let valid = loan_write(text) { |w|
                {
                    let s = array_span(w@data);
                    store(element(s, usize(1)), u8(61));
                };
                let present = selected(w, usize(1));
                let missing = selected(w, usize(2));
                match present {
                    None => { false },
                    Some(value) => {
                        match missing {
                            None => { value == u8(61) },
                            Some(other) => { false },
                        }
                    },
                }
            };
            let Text { data: final_data, used } = text;
            release_heap(final_data);
            assert(valid);
            assert(used == usize(2));
        },
    }
}
