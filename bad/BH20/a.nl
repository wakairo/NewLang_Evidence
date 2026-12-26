sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn bad(d: HeapArray<u8>, ready: bool) -> usize {
    let s = Sent::Refused(d);
    let n = loan_read(s) { |r|
        match r {
            Done(m) => { read(m) },
            Refused(h) => { len(array_span(h)) },
        }
    };
    match s {
        Done(m) => { m },
        Refused(h) => {
            release_heap(h);
            n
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
