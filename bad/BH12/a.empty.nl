sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = loan_read(d) { |r|
        Sent::Refused(d)
    };
    match s {
        Done(n) => { true },
        Refused(h) => {
            release_heap(h);
            false
        },
    }
}
fn main() -> unit { unit }
