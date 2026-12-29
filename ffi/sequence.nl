unchecked extern(c) fn stamp() -> u32;
unchecked extern(c) fn mark(n: u32) -> unit;
sum Batch { Found(HeapArray<u8>), Missing, }
fn touch() -> u32 { stamp() }
fn bridge() -> u32 { touch() }
fn execute_calls() -> Batch {
    let first = bridge();
    bridge();
    let last = bridge();
    mark(last);
    let size = if (first == u32(7) && last == u32(21)) { usize(5) } else { usize(2) };
    match try_heap_array<u8>(size) {
        None => { Batch::Missing },
        Some(data) => { Batch::Found(data) },
    }
}
export(c) fn execute() -> usize {
    match execute_calls() {
        Missing => { usize(0) },
        Found(data) => {
            let n = loan_read(data) { |r| len(array_span(r)) };
            release_heap(data);
            n
        },
    }
}
