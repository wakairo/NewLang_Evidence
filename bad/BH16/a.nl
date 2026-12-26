fn bad(small: bool) -> u8 {
    let o = if (small) { try_heap_array<u8>(usize(2)) } else { try_heap_array<u8>(usize(4)) };
    match o {
        None => { u8(0) },
        Some(b) => {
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
