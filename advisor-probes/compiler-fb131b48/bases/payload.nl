struct Pair { a: usize, b: usize }
sum Slot { Empty, Full(Pair) }
fn bump(s: ref<write,Slot>, by: usize) -> usize {
    match s {
        Empty => { usize(0) },
        Full(p) => {
            let was = read(p@a);
            if (by < usize(8)) { store(p@a, by); } else { store(p@b, usize(3)); };
            if (read(p@b) < usize(8)) { read(p@b) } else { was }
        },
    }
}
export(c) fn go(nonnull s: span<read,u8>, n: usize, k: usize) -> usize {
    let first = if (n < usize(8)) { Slot::Full(Pair { a: n, b: usize(2) }) } else { Slot::Empty };
    let slot = first;
    let r = loan_write(slot) { |w| bump(w, k) };
    if (r < len(s)) { usize(read(element(s, r))) } else { r }
}
