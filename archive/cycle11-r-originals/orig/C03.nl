struct Wide { a: u64, b: u64 }

fn bytes(n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { true },
        Some(b) => { release_heap(b); false },
    }
}

fn halves(n: usize) -> bool {
    match try_heap_array<u16>(n) {
        None => { true },
        Some(b) => { release_heap(b); false },
    }
}

fn wides(n: usize) -> bool {
    match try_heap_array<Wide>(n) {
        None => { true },
        Some(b) => { release_heap(b); false },
    }
}

fn main() -> unit {
    let a = bytes(usize(18446744073709551615));
    let b = halves(usize(9223372036854775808));
    let c = halves(usize(9223372036854775809));
    let d = wides(usize(1152921504606846977));
    let e = bytes(usize(9223372036854775808));
    assert(a);
    assert(b);
    assert(c);
    assert(d);
    assert(e);
    unit
}
