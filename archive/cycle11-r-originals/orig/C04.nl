fn pair(n: usize, m: usize) -> u8 {
    match try_heap_array<u16>(n) {
        None => { u8(0) },
        Some(a) => {
            match try_heap_array<bool>(m) {
                None => { release_heap(a); u8(1) },
                Some(b) => { release_heap(b); release_heap(a); u8(2) },
            }
        },
    }
}

fn main() -> unit {
    let both = pair(usize(3), usize(8));
    let half = pair(usize(3), usize(18446744073709551615));
    assert(both <= u8(2));
    assert(half != u8(2));
    unit
}
