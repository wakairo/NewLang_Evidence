struct Buffer { data: HeapArray<u8> }

fn reset(w: ref<write,Buffer>) -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(next) => { release_heap(replace(w@data, next)) },
    }
}

fn forward(w: ref<write,Buffer>) -> unit { reset(w) }

fn main() -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(first) => {
            let buffer = Buffer { data: first };
            loan_write(buffer) { |r| forward(r) };
            let Buffer { data } = buffer;
            release_heap(data)
        },
    }
}
