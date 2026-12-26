// The data to send, owned by the sender. `at` bytes of the first part are already sent.
struct Last { now: HeapArray<u8>, at: usize, max_speed: usize }
struct More { now: HeapArray<u8>, at: usize, max_speed: usize, next: HeapArray<u8> }
sum Sender { Last(Last), More(More), }
struct SentLast { last: Last, count: usize }
struct SentMore { more: More, count: usize }
sum Sent { Last(SentLast), More(SentMore), }
fn least(a: usize, b: usize) -> usize { if (a <= b) { a } else { b } }
// Copies the next bytes of `from` and returns how many.
fn copy_some(to: span<write,u8>, from: span<read,u8>, at: usize, max_speed: usize) -> usize {
    let size = len(from);
    if (at >= size) { return usize(0); } else { unit };
    let left = size - at;
    let room = len(to);
    let most = least(left, room);
    let n = if (max_speed == usize(0)) { most } else { least(max_speed, most) };
    if (n <= left) { if (n <= room) { copy_elements(subspan(to, usize(0), n), subspan(from, at, n)); n } else { usize(0) } } else { usize(0) }
}
// The position after `n` more bytes; never past `size`.
fn after(at: usize, n: usize, size: usize) -> usize {
    if (at < size) { let left = size - at; if (n < left) { return at + n; } else { unit } } else { unit };
    size
}
fn send_more(s: Sender, to: span<write,u8>) -> Sent {
    match s {
        Last(l) => {
            let Last { now, at, max_speed } = l;
            let size = loan_read(now) { |r| len(array_span(r)) };
            let n = loan_read(now) { |r| copy_some(to, array_span(r), at, max_speed) };
            Sent::Last(SentLast { last: Last { now: now, at: after(at, n, size), max_speed: max_speed }, count: n })
        },
        More(m) => {
            let More { now, at, max_speed, next } = m;
            let size = loan_read(now) { |r| len(array_span(r)) };
            let n = loan_read(now) { |r| copy_some(to, array_span(r), at, max_speed) };
            let sum = after(at, n, size);
            if (sum < size) { return Sent::More(SentMore { more: More { now: now, at: sum, max_speed: max_speed, next: next }, count: n }); } else { unit };
            release_heap(now);
            Sent::Last(SentLast { last: Last { now: next, at: usize(0), max_speed: max_speed }, count: n })
        },
    }
}
fn close_sender(s: Sender) -> unit {
    match s {
        Last(l) => { let Last { now, at, max_speed } = l; release_heap(now) },
        More(m) => { let More { now, at, max_speed, next } = m; release_heap(now); release_heap(next) },
    }
}
fn copied(from: span<read,u8>) -> Option<HeapArray<u8>> {
    let a = match try_heap_array<u8>(len(from)) { None => { return Option<HeapArray<u8>>::None; }, Some(x) => { x }, };
    loan_write(a) { |w| let to = array_span(w); if (len(to) == len(from)) { copy_elements(to, from) } else { unit } };
    Option<HeapArray<u8>>::Some(a)
}
// One call: fills `room` bytes at `used`. The caller goes on until the count is 0.
fn go(s: Sender, i: usize, used: usize, size: usize, out: span<write,u8>, sizes: span<write,usize>) -> usize {
    let cap = len(out);
    if (i >= len(sizes)) { close_sender(s); return i; } else { unit };
    if (used > cap) { close_sender(s); return i; } else { unit };
    let left = cap - used;
    let room = if (size <= left) { size } else { left };
    match send_more(s, subspan(out, used, room)) {
        Last(x) => { let SentLast { last, count } = x; if (count == usize(0)) { close_sender(Sender::Last(last)); return i; } else { unit }; store(element(sizes, i), count); assert(count <= left); go(Sender::Last(last), i + usize(1), used + count, size, out, sizes) },
        More(x) => { let SentMore { more, count } = x; if (count == usize(0)) { close_sender(Sender::More(more)); return i; } else { unit }; store(element(sizes, i), count); assert(count <= left); go(Sender::More(more), i + usize(1), used + count, size, out, sizes) },
    }
}
// Sends everything in pieces of at most `size` bytes; notes the size of each piece. Returns the number of pieces.
export(c) fn t_send(nonnull one: span<read,u8>, two: Option<span<read,u8>>, speed: usize, size: usize, nonnull out: span<write,u8>, nonnull sizes: span<write,usize>) -> usize {
    let a = match copied(one) { None => { return usize(0); }, Some(x) => { x }, };
    let start = match two {
        None => { Sender::Last(Last { now: a, at: usize(0), max_speed: speed }) },
        Some(t) => { match copied(t) { None => { release_heap(a); return usize(0); }, Some(b) => { Sender::More(More { now: a, at: usize(0), max_speed: speed, next: b }) }, } },
    };
    go(start, usize(0), usize(0), size, out, sizes)
}
