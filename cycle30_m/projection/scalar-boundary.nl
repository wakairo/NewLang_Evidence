sum Grown { Enough(HeapArray<u8>), More(HeapArray<u8>), Same(HeapArray<u8>), }
fn grow(old: HeapArray<u8>, want: usize, need: bool) -> Grown { if (need) { match try_heap_array<u8>(want) { None => { Grown::Same(old) }, Some(fresh) => { release_heap(old); Grown::More(fresh) }, } } else { Grown::Enough(old) } }
export(c) fn probe_grow(need: bool) -> u8 {
    match try_heap_array<u8>(usize(4)) {
        None => { u8(0) },
        Some(old) => {
            match grow(old, usize(8), need) {
                More(data) => {
                    let x = loan_read(data) { |r| read(element(array_span(r), usize(6))) };
                    release_heap(data);
                    u8(2)
                },
                Same(data) => {
                    let x = loan_read(data) { |r| read(element(array_span(r), usize(3))) };
                    release_heap(data);
                    u8(3)
                },
                Enough(data) => {
                    let x = loan_read(data) { |r| read(element(array_span(r), usize(3))) };
                    release_heap(data);
                    u8(1)
                },
            }
        },
    }
}
