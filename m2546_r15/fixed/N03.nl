struct Ring { data: HeapArray<u8>, head: usize, count: usize }
fn put(q: ref<write,Ring>, v: u8) -> bool {
    let all = array_span(q@data);
    let n = len(all);
    let head = read(q@head);
    let count = read(q@count);
    if (count < n && head < n) {
        let room = n - head;
        let at = if (count < room) { head + count } else { count - room };
        if (at < n) {
            store(element(all, at), v);
            store(q@count, count + usize(1));
            true
        } else { false }
    } else { false }
}
fn step(q: ref<write,Ring>, head: usize, count: usize, n: usize) -> bool {
    if (count > usize(0) && head < n) {
        let next = head + usize(1);
        store(q@head, if (next < n) { next } else { usize(0) });
        store(q@count, count - usize(1));
        true
    } else { false }
}
fn get(q: ref<write,Ring>) -> Option<u8> {
    let all = array_span(q@data);
    let n = len(all);
    let head = read(q@head);
    let count = read(q@count);
    let v = if (head < n) { read(element(all, head)) } else { u8(0) };
    let ok = step(q, head, count, n);
    if (ok) { Option<u8>::Some(v) } else { Option<u8>::None }
}
fn feed(q: ref<write,Ring>, s: span<read,u8>) -> usize {
    loop (i = usize(0), dropped = usize(0)) {
        if (i < len(s)) {
            if (put(q, read(element(s, i)))) { continue(i + usize(1), dropped); } else {
                let gone = get(q);
                let again = put(q, read(element(s, i)));
                if (dropped < i || dropped == i) {
                    if (again) { continue(i + usize(1), add_cap(dropped, usize(1))); } else { return dropped; }
                } else { return dropped; }
            }
        } else { return dropped; }
    }
}
fn drain(q: ref<write,Ring>) -> usize {
    loop (acc = usize(0)) {
        match get(q) {
            None => { return acc; },
            Some(v) => {
                if (acc <= usize(100000)) {
                    let tens = acc * usize(10);
                    continue(tens + usize(v));
                } else { return acc; }
            },
        }
    }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<u8>(usize(x)) {
        None => { usize(4242) },
        Some(d) => {
            let q = Ring { data: d, head: usize(0), count: usize(0) };
            let dropped = loan_write(q) { |w| feed(w, s) };
            let rest = loan_write(q) { |w| drain(w) };
            let Ring { data, head, count } = q;
            release_heap(data);
            if (count == usize(0) && head < usize(256)) {
                add_cap(if (dropped <= usize(9)) { dropped * usize(100000) } else { usize(0) }, rest)
            } else { usize(1) }
        },
    }
}
