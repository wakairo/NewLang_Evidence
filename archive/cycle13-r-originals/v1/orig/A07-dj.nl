struct Unrelated { flag: bool, width: u16 }

sum UnrelatedState { Idle, Busy(u8), }

fn unrelated_twice(x: u16) -> m16 {
    m16(x) + m16(x)
}

fn unrelated_level(s: UnrelatedState) -> u8 {
    match s {
        Idle => { u8(0) },
        Busy(n) => { n },
    }
}

fn unrelated_width(u: Unrelated) -> u16 {
    if (u@flag) { u@width } else { u16(0) }
}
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
