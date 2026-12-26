sum Box { Empty, Full(HeapArray<u8>), }
fn open_box(n: usize) -> Box {
    match try_heap_array<u8>(n) {
        None => { Box::Empty },
        Some(b) => { Box::Full(b) },
    }
}
fn bad(small: bool) -> u8 {
    let o = if (small) { open_box(usize(2)) } else { open_box(usize(4)) };
    match o {
        Empty => { u8(0) },
        Full(b) => {
            let v = loan_read(b) { |r|
                let s = array_span(r);
                read(element(s, usize(3)))
            };
            release_heap(b);
            v
        },
    }
}
fn main() -> unit {
    let r = bad(true);
}
