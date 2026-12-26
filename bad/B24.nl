fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
struct Pair { a: HeapArray<u8>, b: HeapArray<u8> }
fn work(p: Pair) -> usize {
    loop (i = usize(0)) {
        if (i < usize(3)) {
            let Pair { a, b } = p;
            release_heap(a);
            release_heap(b);
            continue(i + usize(1));
        } else {
            let Pair { a, b } = p;
            release_heap(a);
            release_heap(b);
            return i;
        }
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<u8>(usize(4)) {
                None => { release_heap(a) },
                Some(b) => {
                    let k = work(Pair { a: a, b: b });
                    unit
                },
            }
        },
    }
}
