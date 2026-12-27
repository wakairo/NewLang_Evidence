// Writes all the orders of some letters, one in each line.
struct Output { used: usize, full: bool }
fn put(to: span<write,u8>, o: ref<write,Output>, c: u8) -> unit {
    let used = read(o@used);
    if (used < len(to)) {
        store(element(to, used), c);
        store(o@used, used + usize(1));
    } else { store(o@full, true); }
}
fn exchange(a: span<write,u8>, i: usize, j: usize) -> unit {
    if (i >= len(a) || j >= len(a)) { return unit; } else { unit };
    let x = read(element(a, i));
    store(element(a, i), read(element(a, j)));
    store(element(a, j), x);
}
fn permute(items: span<write,u8>, at: usize, to: span<write,u8>, o: ref<write,Output>) -> unit {
    if (at >= len(items)) {
        loop (i = usize(0)) {
            if (i >= len(items)) { break unit; } else { unit };
            put(to, o, read(element(items, i)));
            continue(i + usize(1));
        };
        put(to, o, u8(10));
        return unit;
    } else { unit };
    loop (i = at) {
        if (i >= len(items)) { return unit; } else { unit };
        exchange(items, at, i);
        permute(items, at + usize(1), to, o);
        exchange(items, at, i);
        continue(i + usize(1));
    }
}
// The size of the text, or -1 if it does not fit.
export(c) fn permutations(nonnull items: span<write,u8>, nonnull to: span<write,u8>) -> i64 {
    let output = Output { used: usize(0), full: false };
    loan_write(output) { |o|
        permute(items, usize(0), to, o);
        let used = read(o@used);
        if (read(o@full) || used > usize(9223372036854775807)) { i64(-1) } else { i64(used) }
    }
}
