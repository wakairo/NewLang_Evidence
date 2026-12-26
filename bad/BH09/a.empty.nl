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
fn main() -> unit { unit }
