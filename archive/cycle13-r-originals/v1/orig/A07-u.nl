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
fn main() -> unit {
    match try_heap_array<u32>(usize(3)) {
        None => { unit },
        Some(b) => {
            let t = Stack { cells: b, depth: usize(0) };
            let p0 = loan_write(t) { |w| stack_push(w, u32(10)) };
            assert(p0);
            let p1 = loan_write(t) { |w| stack_push(w, u32(11)) };
            assert(p1);
            let p2 = loan_write(t) { |w| stack_push(w, u32(12)) };
            assert(p2);
            let p3 = loan_write(t) { |w| stack_push(w, u32(13)) };
            let p3_n = if (p3) { u8(1) } else { u8(0) };
            assert(p3_n == u8(0));
            let d = t@depth;
            assert(d == usize(3));
            end_stack(t)
        },
    }
}
