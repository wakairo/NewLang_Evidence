fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
struct Unsent { data: HeapArray<u8>, code: usize }
sum Sent { Done(usize), Refused(Unsent), }
fn work(d: HeapArray<u8>, x: u8) -> usize {
    let s = Sent::Refused(Unsent { data: d, code: usize(x) });
    let v = loan_read(d) { |r| get(array_span(r), usize(0)) };
    match s {
        Done(k) => { k },
        Refused(u) => {
            let Unsent { data, code } = u;
            release_heap(data);
            usize(v)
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
