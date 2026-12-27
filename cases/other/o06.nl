struct Queue { data: HeapArray<u8>, used: usize, puts: usize, drops: usize }
fn count_up(r: ref<write,usize>) -> unit {
    let v = read(r);
    if (v < usize(1000000)) { store(r, v + usize(1)) } else { unit }
}
fn put(q: ref<write,Queue>, x: u8) -> unit {
    let s = array_span(q@data);
    if (read(q@used) < len(s)) {
        count_up(q@puts);
        store(element(s, read(q@used)), x);
        count_up(q@used)
    } else { count_up(q@drops) }
}
fn run(n: usize) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7000) },
        Some(b) => {
            let q = Queue { data: b, used: usize(0), puts: usize(0), drops: usize(0) };
            loan_write(q) { |w| put(w, u8(1)); put(w, u8(2)); put(w, u8(3)) };
            let Queue { data, used, puts, drops } = q;
            release_heap(data);
            if (used < usize(10)) { if (puts < usize(10)) { if (drops < usize(10)) {
                let a = used * usize(100);
                let c = puts * usize(10);
                let d = a + c;
                d + drops
            } else { usize(1) } } else { usize(2) } } else { usize(3) }
        },
    }
}
fn main() -> unit {
    let a = run(usize(2));
    assert(a == usize(221));
    let b = run(usize(5));
    assert(b == usize(330));
    let c = run(usize(0));
    assert(c == usize(3));
}
