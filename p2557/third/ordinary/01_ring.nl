struct Ring { data: HeapArray<u8>, head: usize, used: usize }
fn push(r: ref<write,Ring>, x: u8) -> bool {
    let d = array_span(r@data);
    let cap = len(d);
    let used = read(r@used);
    let head = read(r@head);
    if (used >= cap || head >= cap) { return false; } else { unit };
    let room = cap - head;
    let at = if (used < room) { head + used } else { used - room };
    store(element(d, at), x);
    store(r@used, used + usize(1));
    true
}
fn pop(r: ref<write,Ring>) -> Option<u8> {
    let d = array_span(r@data);
    let used = read(r@used);
    let head = read(r@head);
    if (used == usize(0) || head >= len(d)) { return Option<u8>::None; } else { unit };
    let x = read(element(d, head));
    let next = head + usize(1);
    store(r@head, if (next == len(d)) { usize(0) } else { next });
    store(r@used, used - usize(1));
    Option<u8>::Some(x)
}
fn drain(r: ref<write,Ring>) -> u64 {
    loop (sum = u64(0)) {
        match pop(r) {
            None => { break sum; },
            Some(x) => { if (sum < u64(100000)) { continue(sum + u64(x)); } else { break sum; } },
        }
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(h) => {
            let ring = Ring { data: h, head: usize(0), used: usize(0) };
            let got = loan_write(ring) { |r|
                let a = push(r, u8(1));
                let b = push(r, u8(2));
                let c = pop(r);
                let d = push(r, u8(3)) && push(r, u8(4)) && push(r, u8(5));
                let e = push(r, u8(6));
                let sum = drain(r);
                if (a && b && d) { if (e) { u64(0) } else { sum } } else { u64(0) }
            };
            let Ring { data, head, used } = ring;
            release_heap(data);
            assert(got == u64(14));
        },
    }
}
