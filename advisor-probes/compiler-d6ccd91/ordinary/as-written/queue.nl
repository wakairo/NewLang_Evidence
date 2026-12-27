// A queue in a ring of bytes.
struct Queue { data: HeapArray<u8>, head: usize, count: usize }
fn push(q: ref<write,Queue>, v: u8) -> bool {
    let room = array_span(q@data);
    let head = read(q@head);
    let count = read(q@count);
    if (count >= len(room) || head >= len(room)) { return false; } else { unit };
    let free = len(room) - head;
    let at = if (count < free) { head + count } else { count - free };
    if (at >= len(room)) { return false; } else { unit };
    store(element(room, at), v);
    store(q@count, count + usize(1));
    true
}
fn pop(q: ref<write,Queue>) -> Option<u8> {
    let room = array_span(q@data);
    let head = read(q@head);
    let count = read(q@count);
    if (count == usize(0) || head >= len(room)) { return Option<u8>::None; } else { unit };
    let v = read(element(room, head));
    let next = head + usize(1);
    store(q@head, if (next == len(room)) { usize(0) } else { next });
    store(q@count, count - usize(1));
    Option<u8>::Some(v)
}
// Every byte goes through the queue; the bytes come out delayed by the size of the ring.
export(c) fn delay(nonnull s: span<read,u8>, nonnull out: span<write,u8>, size: usize) -> i64 {
    if (size == usize(0) || size > usize(65536)) { return i64(-1); } else { unit };
    match try_heap_array<u8>(size) {
        None => { i64(-2) },
        Some(data) => {
            let q = Queue { data: data, head: usize(0), count: usize(0) };
            let n = loan_write(q) { |w|
                loop (i = usize(0), o = usize(0)) {
                    if (i >= len(s) || o >= len(out)) { break o; } else { unit };
                    let c = read(element(s, i));
                    if (push(w, c)) { continue(i + usize(1), o); } else { unit };
                    match pop(w) {
                        None => { break o; },
                        Some(v) => { store(element(out, o), v); continue(i, o + usize(1)); },
                    }
                }
            };
            let Queue { data, head, count } = q;
            release_heap(data);
            if (n > usize(1000000000)) { i64(-3) } else { i64(n) }
        },
    }
}
