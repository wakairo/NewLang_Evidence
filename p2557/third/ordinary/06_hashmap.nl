struct Slot { key: u32, value: u32, full: bool }
struct Map { slots: HeapArray<Slot>, count: usize }
fn start(key: u32, n: usize) -> usize {
    if (n == usize(0)) { return usize(0); } else { unit };
    let h = m64(usize(key)) * m64(2654435761);
    usize(h) % n
}
fn locate(s: span<read,Slot>, key: u32) -> Option<usize> {
    let n = len(s);
    if (n == usize(0)) { return Option<usize>::None; } else { unit };
    loop (i = usize(0), at = start(key, n)) {
        if (i >= n || at >= n) { return Option<usize>::None; } else { unit };
        let e = element(s, at);
        if (read(e@full)) {
            if (read(e@key) == key) { return Option<usize>::Some(at); } else { unit };
        } else { return Option<usize>::Some(at); };
        let next = at + usize(1);
        continue(i + usize(1), if (next == n) { usize(0) } else { next });
    }
}
fn put(m: ref<write,Map>, key: u32, value: u32) -> bool {
    let s = array_span(m@slots);
    match locate(s, key) {
        None => { false },
        Some(at) => {
            if (at >= len(s)) { return false; } else { unit };
            let e = element(s, at);
            if (read(e@full)) { unit } else {
                let c = read(m@count);
                if (c < len(s)) { store(m@count, c + usize(1)); } else { return false; }
            };
            store(e, Slot { key: key, value: value, full: true });
            true
        },
    }
}
fn get(m: ref<read,Map>, key: u32) -> Option<u32> {
    let s = array_span(m@slots);
    match locate(s, key) {
        None => { Option<u32>::None },
        Some(at) => {
            if (at >= len(s)) { return Option<u32>::None; } else { unit };
            let e = read(element(s, at));
            if (e@full) { Option<u32>::Some(e@value) } else { Option<u32>::None }
        },
    }
}
fn main() -> unit {
    match try_heap_array<Slot>(usize(16)) {
        None => { unit },
        Some(h) => {
            let m = Map { slots: h, count: usize(0) };
            let ok = loan_write(m) { |w| put(w, u32(7), u32(70)) && put(w, u32(23), u32(230)) && put(w, u32(7), u32(71)) };
            let v = loan_read(m) { |r| get(r, u32(7)) };
            let Map { slots, count } = m;
            release_heap(slots);
            assert(ok);
            assert(count == usize(2));
            match v { None => { assert(false); }, Some(x) => { assert(x == u32(71)); } }
        },
    }
}
