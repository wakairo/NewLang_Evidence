// What to send: `first`, then `second` when it is not empty. `at` bytes of the current part are already sent.
struct Sender { first: HeapArray<u8>, second: HeapArray<u8>, on_second: bool, at: usize, max_speed: usize }
fn least(a: usize, b: usize) -> usize { if (a <= b) { a } else { b } }
// Copies the next bytes of `from`, moves `at`, and returns how many.
fn copy_some(to: span<write,u8>, from: span<read,u8>, at: ref<write,usize>, max_speed: usize) -> usize {
    let size = len(from);
    let start = read(at);
    if (start >= size) { return usize(0); } else { unit };
    let left = size - start;
    let room = len(to);
    let most = least(left, room);
    let n = if (max_speed == usize(0)) { most } else { least(max_speed, most) };
    if (n > left) { return usize(0); } else { unit };
    if (n > room) { return usize(0); } else { unit };
    let out = subspan(to, usize(0), n); let src = subspan(from, start, n);
    loop (i = usize(0)) { if (i < n) { store(element(out, i), read(element(src, i))); continue(i + usize(1)); } else { break unit; } };
    store(at, start + n);
    n
}
fn send_more(s: ref<write,Sender>, to: span<write,u8>) -> usize {
    let speed = read(s@max_speed);
    if (read(s@on_second)) { return copy_some(to, array_span(s@second), s@at, speed); } else { unit };
    let n = copy_some(to, array_span(s@first), s@at, speed);
    let done = read(s@at) == len(array_span(s@first));
    if (done) { store(s@on_second, true); store(s@at, usize(0)) } else { unit };
    n
}
fn close_sender(s: Sender) -> unit {
    let Sender { first, second, on_second, at, max_speed } = s;
    release_heap(first); release_heap(second)
}
