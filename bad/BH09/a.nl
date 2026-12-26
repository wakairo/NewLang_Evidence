sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = Sent::Refused(d);
    if (ready) {
        match s {
            Done(n) => { },
            Refused(h) => { release_heap(h); },
        };
    } else { };
    true
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
