// Counts words with an open table of positions in the text.
struct Slot { at: usize, size: usize, count: u32 }
fn letter(c: u8) -> bool { { c >= u8(97) && c <= u8(122) } || { c >= u8(65) && c <= u8(90) } }
fn word_end(s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i >= len(s)) { return i; } else { unit };
        if (letter(read(element(s, i)))) { continue(i + usize(1)); } else { return i; }
    }
}
fn hash(w: span<read,u8>) -> m32 {
    loop (i = usize(0), h = m32(2166136261)) {
        if (i >= len(w)) { return h; } else { unit };
        let x = h * m32(16777619);
        continue(i + usize(1), x + m32(usize(read(element(w, i)))));
    }
}
fn equal(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) { return false; } else { unit };
    loop (i = usize(0)) {
        if (i >= len(a) || i >= len(b)) { return true; } else { unit };
        if (read(element(a, i)) != read(element(b, i))) { return false; } else { continue(i + usize(1)); }
    }
}
fn add(s: span<read,u8>, table: span<write,Slot>, at: usize, size: usize) -> bool {
    if (at > len(s) || len(table) == usize(0)) { return false; } else { unit };
    if (size > { len(s) - at }) { return false; } else { unit };
    let w = subspan(s, at, size);
    let first = usize(hash(w)) % len(table);
    loop (i = first, tries = usize(0)) {
        if (tries >= len(table) || i >= len(table)) { return false; } else { unit };
        let e = element(table, i);
        let old = read(e);
        if (old@count == u32(0)) { store(e, Slot { at: at, size: size, count: u32(1) }); return true; } else { unit };
        if (old@at <= len(s)) {
            if (old@size <= { len(s) - old@at }) {
                if (equal(subspan(s, old@at, old@size), w)) {
                    if (old@count == u32(4294967295)) { return false; } else { unit };
                    store(e@count, old@count + u32(1));
                    return true;
                } else { unit };
            } else { unit };
        } else { unit };
        let next = i + usize(1);
        continue(if (next == len(table)) { usize(0) } else { next }, tries + usize(1));
    }
}
fn fill(s: span<read,u8>, table: span<write,Slot>) -> bool {
    loop (i = usize(0)) {
        if (i >= len(s)) { return true; } else { unit };
        if (letter(read(element(s, i)))) {
            let end = word_end(s, i);
            if (end <= i) { return false; } else { unit };
            if (add(s, table, i, end - i)) { continue(end); } else { return false; }
        } else { continue(i + usize(1)); }
    }
}
fn most(table: span<read,Slot>) -> u32 {
    loop (i = usize(0), m = u32(0)) {
        if (i >= len(table)) { return m; } else { unit };
        let e = element(table, i); let c = read(e@count);
        continue(i + usize(1), if (c > m) { c } else { m });
    }
}
export(c) fn top_count(nonnull s: span<read,u8>, slots: usize) -> i64 {
    match try_heap_array<Slot>(slots) {
        None => { i64(-1) },
        Some(t) => {
            let ok = loan_write(t) { |w| fill(s, array_span(w)) };
            let m = loan_read(t) { |r| most(array_span(r)) };
            release_heap(t);
            if (ok) { i64(m) } else { i64(-2) }
        },
    }
}
