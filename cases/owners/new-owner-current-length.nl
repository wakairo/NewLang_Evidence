sum Parcel { Ready(HeapArray<u8>), Empty, }
fn route(original: HeapArray<u8>) -> Parcel {
    match try_heap_array<u8>(usize(2)) {
        None => { release_heap(original); Parcel::Empty },
        Some(new_space) => {
            release_heap(original); Parcel::Ready(new_space)
        },
    }
}
fn forward(original: HeapArray<u8>) -> Parcel { route(original) }
fn main() -> unit {
    match try_heap_array<u8>(usize(7)) {
        None => { unit },
        Some(x) => {
            let before = loan_read(x) { |q| len(array_span(q)) };
            match forward(x) {
                Ready(r) => {
                    loan_read(r) { |q|
                        let s = array_span(q);
                        if (usize(5) < len(s)) {
                            let v = read(element(s, usize(5)));
                            assert(v == u8(0))
                        } else { unit }
                    };
                    release_heap(r)
                },
                Empty => { unit },
            }
        },
    }
}
