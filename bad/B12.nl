struct Unsent { data: HeapArray<u8>, code: usize }
sum Sent { Done(usize), Refused(Unsent), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        release_heap(d);
        Sent::Done(usize(1))
    } else { Sent::Refused(Unsent { data: d, code: usize(3) }) }
}
fn work(d: HeapArray<u8>, x: u8) -> usize {
    match send(d, x == u8(1)) {
        Done(k) => {
            release_heap(d);
            k
        },
        Refused(u) => {
            let Unsent { data, code } = u;
            release_heap(data);
            code
        },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(d) => {
            let r = work(d, u8(7));
            unit
        },
    }
}
