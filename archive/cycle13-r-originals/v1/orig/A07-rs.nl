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
fn main() -> unit {
    match try_heap_array<u32>(usize(0)) {
        None => { unit },
        Some(b) => {
            let t = Stack { cells: b, depth: usize(0) };
            let p0 = loan_write(t) { |w| relay_call(w, u32(10)) };
            let p0_n = if (p0) { u8(1) } else { u8(0) };
            assert(p0_n == u8(0));
            let d = t@depth;
            assert(d == usize(0));
            end_stack(t)
        },
    }
}
