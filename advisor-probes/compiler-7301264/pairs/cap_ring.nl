// A ring of bytes with a count.
struct Ring { head: usize, count: usize }
fn give(r: ref<write,Ring>, room: span<write,u8>, x: u8) -> bool {
    let head = read(r@head); let count = read(r@count);
    if (len(room) > usize(9223372036854775807)) { return false; } else { unit };
    if (count >= len(room) || head >= len(room)) { return false; } else { unit };
    let at = { head + count } % len(room);
    store(element(room, at), x);
    store(r@count, count + usize(1));
    true
}
fn pop(r: ref<write,Ring>, room: span<read,u8>) -> Option<u8> {
    let head = read(r@head); let count = read(r@count);
    if (count == usize(0) || head >= len(room)) { return Option<u8>::None; } else { unit };
    let x = read(element(room, head));
    store(r@head, { head + usize(1) } % len(room));
    store(r@count, count - usize(1));
    Option<u8>::Some(x)
}
// Even bytes go in; an odd byte takes one out and adds it to the sum.
export(c) fn ring_sum(nonnull ops: span<read,u8>, nonnull room: span<write,u8>) -> m32 {
    let r = Ring { head: usize(0), count: usize(0) };
    loan_write(r) { |w|
        loop (i = usize(0), sum = m32(0)) {
            if (i >= len(ops)) { break sum; } else { unit };
            let op = read(element(ops, i));
            if (op % u8(2) == u8(0)) { give(w, room, op); continue(i + usize(1), sum); } else { unit };
            let more = match pop(w, room) { None => { m32(0) }, Some(x) => { m32(usize(x)) }, };
            continue(i + usize(1), sum + more);
        }
    }
}
fn main() -> unit { unit }
