fn copied(from: span<read,u8>) -> Option<HeapArray<u8>> {
    let a = match try_heap_array<u8>(len(from)) { None => { return Option<HeapArray<u8>>::None; }, Some(x) => { x }, };
    loan_write(a) { |w| let to = array_span(w); if (len(to) == len(from)) { copy_elements(to, from) } else { unit } };
    Option<HeapArray<u8>>::Some(a)
}
// Calls send_more once for each entry of `rooms`, with that much room, and notes in `sizes` what each call returned. Returns the number of calls.
export(c) fn t_send(nonnull one: span<read,u8>, nonnull two: span<read,u8>, speed: usize, nonnull rooms: span<read,usize>, nonnull out: span<write,u8>, nonnull sizes: span<write,usize>) -> usize {
    let a = match copied(one) { None => { return usize(0); }, Some(x) => { x }, };
    let b = match copied(two) { None => { release_heap(a); return usize(0); }, Some(x) => { x }, };
    let s = Sender { first: a, second: b, on_second: false, at: usize(0), max_speed: speed };
    let cap = len(out);
    let k = loop (i = usize(0), used = usize(0)) {
        if (i >= len(sizes)) { break i; } else { unit };
        if (i >= len(rooms)) { break i; } else { unit };
        if (used > cap) { break i; } else { unit };
        let left = cap - used;
        let size = read(element(rooms, i));
        let room = if (size <= left) { size } else { left };
        let n = loan_write(s) { |r| send_more(r, subspan(out, used, room)) };
        store(element(sizes, i), n);
        assert(n <= left);
        continue(i + usize(1), used + n);
    };
    close_sender(s);
    k
}
