extern(c, struct cfg_table) type Table;
unchecked extern(c) fn cfg_put(t: ref<write,Table>, key: span<read,u8>, value: span<read,u8>) -> i32;

struct Copy { data: HeapArray<u8>, used: usize }
sum Copied { Ready(Copy), NoMemory, }
sum Place { At(usize), Missing, }

fn find(s: span<read,u8>, x: u8) -> Place {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { return Place::At(i); } else { continue(i + usize(1)); }
        } else { return Place::Missing; }
    }
}

fn upper(c: u8) -> u8 {
    if (c >= u8(97)) {
        if (c <= u8(122)) { c - u8(32) } else { c }
    } else { c }
}

fn copy_upper(from: span<read,u8>) -> Copied {
    let d = match try_heap_array<u8>(len(from)) {
        None => { return Copied::NoMemory; },
        Some(x) => { x },
    };
    let used = loan_write(d) { |w|
        let to = array_span(w);
        loop (i = usize(0)) {
            if (i < len(from) && i < len(to)) {
                let c = read(element(from, i));
                if (c == u8(32)) { break i; } else { };
                store(element(to, i), upper(c));
                continue(i + usize(1));
            } else { break i; }
        }
    };
    Copied::Ready(Copy { data: d, used: used })
}

fn put_copy(t: ref<write,Table>, key: span<read,u8>, c: Copy) -> i32 {
    let used = c@used;
    let code = loan_read(c) { |r|
        let s = array_span(r@data);
        if (used <= len(s)) { cfg_put(t, key, subspan(s, usize(0), used)) } else { i32(-9) }
    };
    let Copy { data, used: gone } = c;
    release_heap(data);
    code
}

export(c) fn cfg_line(nonnull t: ref<write,Table>, nonnull cstr line: span<read,u8>) -> i32 {
    let at = match find(line, u8(61)) {
        Missing => { return i32(-1); },
        At(i) => { i },
    };
    if (at < len(line)) { } else { return i32(-1); };
    if (at == usize(0)) { return i32(-2); } else { };
    let rest = len(line) - at;
    let key = subspan(line, usize(0), at);
    let tail = subspan(line, at, rest);
    if (usize(0) < len(tail)) {
        let m = len(tail) - usize(1);
        match copy_upper(subspan(tail, usize(1), m)) {
            NoMemory => { i32(-3) },
            Ready(c) => { put_copy(t, key, c) },
        }
    } else { i32(-4) }
}
