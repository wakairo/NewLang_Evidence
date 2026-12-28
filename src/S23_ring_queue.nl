struct Queue { slots: HeapArray<u32>, head: usize, count: usize }

fn enqueue(q: ref<write,Queue>, x: u32) -> bool {
    let slots = array_span(q@slots);
    let room = len(slots);
    let head = read(q@head);
    let count = read(q@count);
    if (count < room && head < room) {
        let left = room - head;
        let at = if (count < left) { head + count } else { count - left };
        assert(at < room);
        store(element(slots, at), x);
        store(q@count, count + usize(1));
        true
    } else { false }
}

fn dequeue(q: ref<write,Queue>) -> Option<u32> {
    let slots = array_span(q@slots);
    let head = read(q@head);
    let count = read(q@count);
    if (count > usize(0) && head < len(slots)) {
        let x = read(element(slots, head));
        store(q@head, { head + usize(1) } % len(slots));
        store(q@count, count - usize(1));
        Option<u32>::Some(x)
    } else { Option<u32>::None }
}

fn take_or(q: ref<write,Queue>, other: u32) -> u32 {
    match dequeue(q) { None => { other }, Some(x) => { x }, }
}

fn main() -> unit {
    match try_heap_array<u32>(usize(3)) {
        None => { assert(false); },
        Some(slots) => {
            let q = Queue { slots: slots, head: usize(0), count: usize(0) };
            let a = loan_write(q) { |w| enqueue(w, u32(1)) };
            let b = loan_write(q) { |w| enqueue(w, u32(2)) };
            let c = loan_write(q) { |w| enqueue(w, u32(3)) };
            let full = loan_write(q) { |w| enqueue(w, u32(4)) };
            assert(a && b && c && !full);
            let first = loan_write(q) { |w| take_or(w, u32(0)) };
            let wrapped = loan_write(q) { |w| enqueue(w, u32(5)) };
            assert(first == u32(1) && wrapped);
            let second = loan_write(q) { |w| take_or(w, u32(0)) };
            let third = loan_write(q) { |w| take_or(w, u32(0)) };
            let fourth = loan_write(q) { |w| take_or(w, u32(0)) };
            let empty = loan_write(q) { |w| take_or(w, u32(77)) };
            assert(second == u32(2) && third == u32(3) && fourth == u32(5) && empty == u32(77));
            let Queue { slots: memory, head, count } = q;
            release_heap(memory);
        },
    }
}
