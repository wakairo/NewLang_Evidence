struct Seat { row: u32, taken: bool }
fn limit() -> usize { usize(1000000) }
fn count(s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0), n = usize(0)) {
        if (i >= len(s)) { break n; } else { unit };
        let hit = read(element(s, i)) == x;
        continue(i + usize(1), if (hit) { n + usize(1) } else { n });
    }
}
fn number(s: span<read,u8>) -> Option<usize> {
    loop (i = usize(0), v = usize(0)) {
        if (i >= len(s)) { return Option<usize>::Some(v); } else { unit };
        let c = read(element(s, i));
        if (c < u8(48) || c > u8(57)) { return Option<usize>::None; } else { unit };
        if (v > limit()) { return Option<usize>::None; } else { unit };
        continue(i + usize(1), v * usize(10) + usize(c - u8(48)));
    }
}
fn middle(a: usize, b: usize) -> usize {
    if (a > limit() || b > limit()) { return usize(0); } else { unit };
    { a + b } / usize(2)
}
fn sit(seats: span<write,Seat>, i: usize) -> bool {
    if (i >= len(seats)) { return false; } else { unit };
    let seat = element(seats, i);
    if (read(seat@taken)) { return false; } else { unit };
    store(seat@taken, true);
    true
}
export(c) fn run(nonnull in: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> i32 {
    store(used, usize(0));
    if (len(in) > limit()) { return i32(1); } else { unit };
    let n = count(in, u8(10));
    if (n >= len(out)) { return i32(2); } else { unit };
    store(element(out, n), u8(1));
    let m = match number(in) { None => { usize(0) }, Some(v) => { v } };
    store(used, middle(n, m));
    i32(0)
}
