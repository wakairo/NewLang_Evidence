struct Table { keys: HeapArray<u32>, marks: HeapArray<bool> }

fn end_table(t: Table) -> usize {
    let Table { keys, marks } = t;
    let n = loan_read(keys) { |r| len(array_span(r)) };
    release_heap(keys);
    release_heap(marks);
    n
}

fn table_size(n: usize) -> usize {
    match try_heap_array<u32>(n) {
        None => { usize(0) },
        Some(keys) => {
            match try_heap_array<bool>(n) {
                None => {
                    release_heap(keys);
                    return usize(0);
                },
                Some(marks) => {
                    end_table(Table { keys: keys, marks: marks })
                },
            }
        },
    }
}
fn main() -> unit {
    let n = table_size(usize(0));
    assert(n == usize(0));
    let m = table_size(usize(6));
    assert(m <= usize(6));
    unit
}
