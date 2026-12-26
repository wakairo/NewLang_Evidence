struct Stack { cells: HeapArray<u32>, depth: usize }

fn stack_push(st: ref<write,Stack>, v: u32) -> bool {
    let cells = array_span(st@cells);
    let at = read(st@depth);
    if (at < len(cells)) {
        store(element(cells, at), v);
        store(st@depth, at + usize(1));
        true
    } else {
        false
    }
}

fn end_stack(st: Stack) -> unit {
    let Stack { cells, depth } = st;
    release_heap(cells)
}
fn relay_call(st: ref<write,Stack>, v: u32) -> bool {
    stack_push(st, v)
}
