struct Unsent { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Unsent), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        release_heap(d);
        Sent::Done(usize(1))
    } else { Sent::Refused(Unsent { data: d, code: i32(11) }) }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        Done(n) => { true },
        Refused(u) => {
            let Unsent { data, code } = u;
            false
        },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
