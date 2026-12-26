fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
fn tag(n: usize) -> usize {
    if (n < usize(1000)) { n + usize(1000) } else { n }
}
sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn send(d: HeapArray<u8>, turn: u8, need: u8) -> Sent {
    if (turn >= need) {
        let n = size_of(d);
        Sent::Done(n)
    } else { Sent::Refused(d) }
}
fn twice(d: HeapArray<u8>, need: u8) -> usize {
    match send(d, u8(1), need) {
        Done(n) => { n },
        Refused(back) => {
            match send(back, u8(2), need) {
                Done(n) => { tag(n) },
                Refused(last) => {
                    release_heap(last);
                    usize(9)
                },
            }
        },
    }
}
export(c) fn go(n: usize, need: u8) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { twice(d, need) },
    }
}
