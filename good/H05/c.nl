fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
fn tag(n: usize) -> usize {
    if (n < usize(1000)) { n + usize(1000) } else { n }
}
struct Unsent { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Unsent), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        Sent::Done(size_of(d))
    } else {
        Sent::Refused(Unsent { data: d, code: i32(11) })
    }
}
fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    match send(d, ready) {
        Done(n) => { n },
        Refused(u) => {
            let Unsent { data, code } = u;
            let m = size_of(data);
            if (code == i32(11)) { tag(m) } else { usize(5) }
        },
    }
}
export(c) fn go(n: usize, ready: bool) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { settle(d, ready) },
    }
}
